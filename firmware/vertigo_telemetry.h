#pragma once

#include <array>
#include <cmath>
#include <cstdio>
#include <string>

#include "esphome.h"

namespace micronova_diag {

class VertigoTelemetry {
 public:
  using Request = std::array<uint8_t, 2>;
  using Sensors = std::array<esphome::sensor::Sensor *, 6>;
  using Snapshots = std::array<esphome::text_sensor::TextSensor *, 3>;

  void configure(Sensors live, Snapshots snapshots) {
    this->live_ = live;
    this->snapshots_ = snapshots;
    this->bytes_.fill(-1);
  }

  bool active() const { return this->active_; }

  bool begin_cycle() {
    if (!this->live_[0] || this->stove_state_ < 0) return false;
    this->active_ = true;
    this->live_index_ = 0;
    this->eeprom_budget_ = 12;
    return true;
  }

  void cancel_cycle() { this->active_ = false; }

  void update_stove_state(bool valid, uint8_t value) {
    if (valid) {
      this->stove_state_ = value;
    } else {
      this->invalidate();
    }
  }

  void invalidate() {
    if (!this->live_[0] || this->stove_state_ < 0) return;
    this->stove_state_ = -1;
    this->cancel_cycle();
    this->group_ = 0;
    this->address_ = GROUPS[0][0];
    this->waiting_for_refresh_ = false;
    this->bytes_.fill(-1);
    for (auto *sensor : this->live_) sensor->publish_state(NAN);
    for (auto *snapshot : this->snapshots_) snapshot->publish_state("[]");
  }

  Request request() const {
    if (this->live_index_ < LIVE_REQUESTS.size()) return LIVE_REQUESTS[this->live_index_];
    return {0x20, this->address_};
  }

  bool finish_read(uint32_t now, bool valid, uint8_t value) {
    if (this->live_index_ < LIVE_REQUESTS.size()) {
      this->live_[this->live_index_]->publish_state(valid ? this->decode_live_(value) : NAN);
      ++this->live_index_;
      if (this->live_index_ == LIVE_REQUESTS.size() && this->waiting_for_refresh_) {
        if (now - this->last_refresh_ < REFRESH_MS) this->cancel_cycle();
        else this->waiting_for_refresh_ = false;
      }
      return this->active_;
    }

    const auto &range = GROUPS[this->group_];
    this->bytes_[this->address_ - range[0]] = valid ? value : -1;
    --this->eeprom_budget_;
    if (this->address_ == range[1]) {
      this->publish_snapshot_();
      ++this->group_;
      if (this->group_ == GROUPS.size()) {
        this->group_ = 0;
        this->last_refresh_ = now;
        this->waiting_for_refresh_ = true;
        this->cancel_cycle();
      }
      this->address_ = GROUPS[this->group_][0];
      this->bytes_.fill(-1);
    } else {
      ++this->address_;
      if (this->address_ == 0x1A) this->address_ = 0x25;
      if (this->address_ == 0x4F) this->address_ = 0x50;
      if (this->address_ == 0xEC) this->address_ = 0xEE;
      if (this->address_ == 0xF0) this->address_ = 0xF8;
    }

    if (this->eeprom_budget_ == 0) this->cancel_cycle();
    return this->active_;
  }

 private:
  static constexpr std::array<Request, 6> LIVE_REQUESTS{{
      {0x00, 0x42}, {0x00, 0x0D}, {0x00, 0x37}, {0x00, 0x33}, {0x00, 0x02}, {0x00, 0xA5},
  }};
  static constexpr std::array<std::array<uint8_t, 2>, 3> GROUPS{{{0x00, 0x30}, {0x42, 0x74}, {0xEA, 0xFD}}};
  static constexpr uint32_t REFRESH_MS = 300000;

  float decode_live_(uint8_t raw) const {
    switch (this->live_index_) {
      case 0:
        if (raw != 0) return 10.0f * raw + 250.0f;
        return this->stove_state_ == 0 ? 0.0f : NAN;
      case 1: return 0.1f * raw;
      case 4: return 30.0f + raw;
      default: return raw;
    }
  }

  void publish_snapshot_() {
    const auto &range = GROUPS[this->group_];
    std::string json{"["};
    json.reserve(240);
    for (size_t i = 0; i <= static_cast<size_t>(range[1] - range[0]); ++i) {
      if (i > 0) json += ',';
      json += std::to_string(this->bytes_[i]);
    }
    json += ']';
    this->snapshots_[this->group_]->publish_state(json);
  }

  Sensors live_{};
  Snapshots snapshots_{};
  std::array<int, 0x74 - 0x42 + 1> bytes_{};
  size_t group_{0};
  size_t live_index_{0};
  int stove_state_{-1};
  uint8_t address_{GROUPS[0][0]};
  uint8_t eeprom_budget_{0};
  uint32_t last_refresh_{0};
  bool active_{false};
  bool waiting_for_refresh_{false};
};

}  // namespace micronova_diag
