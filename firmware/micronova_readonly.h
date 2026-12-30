#pragma once

#include <algorithm>
#include <array>
#include <cmath>
#include <cstdio>

#include <driver/gpio.h>

#include "esphome.h"
#include "vertigo_telemetry.h"

namespace micronova_diag {

// The ordinary firmware only calls the read API. Commissioning packages
// expose individual writes with preflight and read-back.
class Reader {
 public:
  enum class UserSetting { POWER, SETPOINT, ROOM_FAN_P1 };
  enum class TraceMode { CONSOLE, FLUE, COMMAND_PROFILE, LIVE_DIAGNOSTICS, EEPROM_PAGE };
  enum class NativeCommand { OFF_PROBE, ON, OFF };
  enum class ManualAction { NONE, ON, OFF, POWER, SETPOINT };

  void use_passive_rx(bool trigger_tx_window = true, bool idle_high = false) {
    this->passive_rx_ = true;
    this->trigger_tx_window_ = trigger_tx_window;
    this->rx_idle_high_ = idle_high;
  }

  void use_esphome_settings_addresses(float setpoint_step = 1.0f) {
    this->requests_[3][1] = 0x7F;
    this->requests_[4][1] = 0x7D;
    this->setpoint_step_ = setpoint_step;
  }

  void enable_monitoring(esphome::text_sensor::TextSensor &result) {
    this->manual_result_ = &result;
    this->requests_[2] = {0x00, 0x5A};
    result.publish_state("Pronta per un comando manuale");
  }

  void set_dashboard_telemetry(VertigoTelemetry::Sensors live, VertigoTelemetry::Snapshots snapshots) {
    this->dashboard_.configure(live, snapshots);
  }

  void disconnect() {
    this->stop();
    this->dashboard_.invalidate();
  }

  void start_combustion_analysis(esphome::text_sensor::TextSensor &result) {
    if (!this->manual_result_ || this->analysis_result_) return;
    if (!this->armed_ || this->ota_locked_ || this->pending_action_ != ManualAction::NONE ||
        this->native_test_ != NativeTest::INACTIVE || this->setting_test_ != SettingTest::INACTIVE ||
        this->console_trace_) {
      result.publish_state("Analisi non disponibile");
      return;
    }
    this->analysis_result_ = &result;
    this->analysis_started_at_ = esphome::millis();
    result.publish_state("Analisi combustione in corso");
  }

  void request_action(ManualAction action, float target = 0.0f) {
    if (!this->manual_result_ || this->ota_locked_ || this->console_trace_ ||
        this->pending_action_ != ManualAction::NONE || this->native_test_ != NativeTest::INACTIVE ||
        this->setting_test_ != SettingTest::INACTIVE)
      return;
    if (!this->armed_ || !this->release_state_valid_) {
      this->manual_result_->publish_state("Comando rifiutato: stato stufa non disponibile");
      return;
    }
    this->pending_action_ = action;
    this->pending_target_ = target;
    this->manual_result_->publish_state("Verifica del comando in corso");
  }

  void arm(bool extended) {
    if (this->ota_locked_ || this->setting_test_ != SettingTest::INACTIVE || this->console_trace_ ||
        this->native_test_ != NativeTest::INACTIVE)
      return;
    this->stop();
    this->armed_ = true;
    this->extended_ = extended;
    this->not_before_ = esphome::millis() + BOOT_SETTLE_MS;
    if (this->passive_rx_ && this->gate_) this->gate_->turn_on();
    if (this->link_) this->link_->publish_state("In attesa");
  }

  bool start_console_trace(esphome::text_sensor::TextSensor &result, TraceMode mode = TraceMode::CONSOLE) {
    if (this->armed_ || this->ota_locked_ || !this->link_ || !this->passive_rx_ || !this->rx_idle_high_)
      return false;
    this->arm(false);
    this->console_trace_ = &result;
    this->console_trace_started_at_ = esphome::millis();
    this->trace_mode_ = mode;
    this->console_values_.fill(-1);
    switch (mode) {
      case TraceMode::CONSOLE: result.publish_state("Traccia console in corso"); break;
      case TraceMode::FLUE: result.publish_state("Confronto fumi in corso"); break;
      case TraceMode::COMMAND_PROFILE: result.publish_state("Verifica registro E8 in corso"); break;
      case TraceMode::LIVE_DIAGNOSTICS: result.publish_state("Lettura registri in corso"); break;
      case TraceMode::EEPROM_PAGE: result.publish_state("Lettura EEPROM in corso"); break;
    }
    return true;
  }

  bool start_eeprom_page(int page, esphome::text_sensor::TextSensor &result) {
    if (page < 0 || page > 15 || !this->start_console_trace(result, TraceMode::EEPROM_PAGE)) return false;
    this->eeprom_request_[1] = static_cast<uint8_t>(page * 16);
    return true;
  }

  bool start_power_test(esphome::text_sensor::TextSensor &result) {
    if (this->power_test_used_ || !this->start_setting_test(UserSetting::POWER, 2, result))
      return false;
    this->power_test_used_ = true;
    return true;
  }

  bool start_native_off_test(esphome::text_sensor::TextSensor &result) {
    return this->start_native_test(NativeCommand::OFF_PROBE, result);
  }

  bool start_native_test(NativeCommand command, esphome::text_sensor::TextSensor &result) {
    if (this->armed_ || this->ota_locked_ || !this->link_ ||
        !this->passive_rx_ || !this->rx_idle_high_ || this->trigger_tx_window_)
      return false;
    if (!this->manual_result_ && this->native_used_[static_cast<size_t>(command)]) {
      result.publish_state("Annullata: comando gia inviato in questo avvio");
      return false;
    }
    this->arm(false);
    this->native_command_ = command;
    this->native_test_ = NativeTest::CHECK_E8;
    this->native_result_ = &result;
    this->native_sent_ = false;
    this->native_samples_ = 0;
    this->native_transition_seen_ = false;
    result.publish_state("Verifica E8 e stato iniziale in corso");
    return true;
  }

  void stop_native_test() {
    if (this->native_test_ != NativeTest::INACTIVE) this->stop();
  }

  bool start_setting_test(UserSetting setting, float target, esphome::text_sensor::TextSensor &result) {
    if (setting == UserSetting::ROOM_FAN_P1 || this->armed_ || this->ota_locked_ || !this->link_ ||
        !this->passive_rx_ || !this->rx_idle_high_ || this->trigger_tx_window_ ||
        this->requests_[3] != Request{0x20, 0x7F} || this->requests_[4] != Request{0x20, 0x7D} ||
        this->setpoint_step_ != 0.5f)
      return false;
    const bool power = setting == UserSetting::POWER;
    const int lower = power ? 2 : 23;
    const int upper = power ? 3 : 24;
    if (!std::isfinite(target))
      return false;
    if (this->manual_result_) {
      const auto min = power ? 1.0f : 7.0f;
      const auto max = power ? 5.0f : 40.0f;
      if (target < min || target > max) return false;
    } else if (target != lower && target != upper) {
      return false;
    }
    const int expected = target == lower ? upper : lower;
    const int scale = power ? 1 : 2;
    const auto encoded = target * scale;
    const auto rounded = std::round(encoded);
    if (std::abs(rounded - encoded) > 0.001f) return false;
    this->prepare_setting_test_(setting, this->requests_[power ? 3 : 4][1], target, static_cast<uint8_t>(rounded),
                                static_cast<uint8_t>(expected * scale), result);
    return true;
  }

  bool start_room_fan_p1_adjustment(esphome::text_sensor::TextSensor &result) {
    if (this->fan_p1_write_sent_ || this->manual_result_ || this->armed_ || this->ota_locked_ || !this->link_ ||
        !this->passive_rx_ || !this->rx_idle_high_ || this->trigger_tx_window_)
      return false;
    this->prepare_setting_test_(UserSetting::ROOM_FAN_P1, 0x13, 190, 26, 32, result);
    return true;
  }

  void stop() {
    if (this->analysis_result_) this->finish_analysis_("Analisi interrotta");
    if (this->pending_action_ != ManualAction::NONE) {
      this->pending_action_ = ManualAction::NONE;
      this->manual_result_->publish_state("Annullata prima dell'invio");
    }
    this->release_state_valid_ = false;
    this->dashboard_.cancel_cycle();
    if (this->console_trace_) {
      this->console_trace_->publish_state("Traccia console interrotta");
      this->console_trace_ = nullptr;
    }
    if (this->setting_test_ != SettingTest::INACTIVE) {
      this->setting_test_result_->publish_state(this->setting_sent_ ? "Esito indeterminato dopo l'invio"
                                                                   : "Prova interrotta prima dell'invio");
      this->setting_test_ = SettingTest::INACTIVE;
      this->setting_test_result_ = nullptr;
    }
    if (this->native_test_ != NativeTest::INACTIVE) {
      this->native_result_->publish_state(this->native_sent_ ? "Verifica interrotta dopo l'invio"
                                                            : "Verifica interrotta prima dell'invio");
      this->native_test_ = NativeTest::INACTIVE;
      this->native_result_ = nullptr;
    }
    if (this->gate_) this->gate_->turn_off();
    if ((!this->armed_ && this->initial_state_published_) || !this->link_) return;
    this->armed_ = false;
    this->initial_state_published_ = true;
    this->phase_ = Phase::IDLE;
    this->read_index_ = 0;
    this->clear_to_send_ = false;
    this->link_->publish_state("Diagnostica disarmata");
    this->state_->publish_state("Sconosciuto");
    this->alarm_->publish_state("Indeterminato");
    for (auto *sensor : this->measurements_) sensor->publish_state(NAN);
  }

  void lock_for_ota() {
    this->ota_locked_ = true;
    this->stop();
  }

  void tick(esphome::uart::UARTComponent &port, esphome::output::BinaryOutput &gate,
            esphome::text_sensor::TextSensor *state, esphome::sensor::Sensor *room,
            esphome::sensor::Sensor *flue, esphome::sensor::Sensor *power,
            esphome::sensor::Sensor *target, esphome::text_sensor::TextSensor *link,
            esphome::text_sensor::TextSensor *alarm) {
    const bool first_tick = this->gate_ == nullptr;
    this->gate_ = &gate;
    this->state_ = state;
    this->alarm_ = alarm;
    this->link_ = link;
    this->measurements_ = {room, flue, power, target};

    if (!this->armed_) {
      if (!this->initial_state_published_) this->stop();
      if (this->manual_result_ && !this->ota_locked_) this->arm(true);
      return;
    }
    if (first_tick && this->passive_rx_) gate.turn_on();
    if (this->pending_action_ != ManualAction::NONE && this->phase_ == Phase::IDLE) {
      this->start_pending_action_();
      return;
    }
    const uint32_t now = esphome::millis();
    if (this->console_trace_ && this->console_trace_expired_(now)) {
      return;
    }
    if (this->native_test_ != NativeTest::INACTIVE && this->native_sent_ &&
        now - this->native_sent_at_ >= NATIVE_MONITOR_LIMIT_MS) {
      this->end_native_test_("Esito indeterminato: termine della finestra di monitoraggio");
      return;
    }
    const auto request = this->current_request_();

    switch (this->phase_) {
      case Phase::IDLE:
        this->wait_for_idle_(port, now);
        break;
      case Phase::PREPARE_GATE:
        if (now - this->phase_since_ >= GATE_SETTLE_MS) {
          gate.turn_on();
          this->phase_since_ = now;
          this->phase_ = Phase::GATE;
        }
        break;
      case Phase::GATE:
        if (now - this->phase_since_ > MAX_GATE_START_MS || !this->line_idle_() || port.available()) {
          this->finish_(now, false, "Linea occupata o finestra scaduta");
        } else if (now - this->phase_since_ >= GATE_SETTLE_MS) {
          if (this->native_test_ == NativeTest::WRITE) {
            if (now - this->native_state_checked_at_ > 300) {
              this->end_native_test_("Annullata: stato iniziale non recente");
              break;
            }
            this->native_used_[static_cast<size_t>(this->native_command_)] = true;
            this->native_sent_ = true;
            this->native_sent_at_ = now;
            this->native_extra_ = false;
            this->last_byte_ = now;
            const auto &frame = this->native_frame_();
            port.write_array(frame.data(), frame.size());
          } else if (this->setting_test_ == SettingTest::WRITE) {
            if (now - this->setting_state_checked_at_ > (this->setting_requires_fresh_state_() ? 300u : 1000u)) {
              this->end_setting_test_("Annullata: stato iniziale non recente");
              break;
            }
            this->write_echo_matches_ = true;
            this->setting_sent_ = true;
            if (this->setting_under_test_ == UserSetting::ROOM_FAN_P1) this->fan_p1_write_sent_ = true;
            port.write_array(this->test_frame_.data(), this->test_frame_.size());
          } else {
            port.write_array(request.data(), request.size());
          }
          if (!this->passive_rx_) gate.turn_off();
          this->phase_ = Phase::REPLY;
          this->phase_since_ = now;
        }
        break;
      case Phase::REPLY:
        if (this->native_test_ == NativeTest::WRITE) {
          this->receive_native_write_(port, now);
        } else if (this->setting_test_ == SettingTest::WRITE) {
          this->receive_setting_write_(port, now);
        } else {
          this->receive_(port, now, request);
        }
        break;
    }
  }

 private:
  enum class Phase { IDLE, PREPARE_GATE, GATE, REPLY };
  enum class SettingTest {
    INACTIVE, CHECK_STATE, CHECK_SETTING, CHECK_FAN_P5, CHECK_STATE_BEFORE_WRITE, WRITE, VERIFY_SETTING, VERIFY_FAN_P5,
    VERIFY_STATE
  };
  enum class NativeTest { INACTIVE, CHECK_E8, CHECK_STATE, WRITE, VERIFY_E8, VERIFY_STATE, VERIFY_FLUE };
  using Request = std::array<uint8_t, 2>;
  static constexpr const char *STATES[] = {
      "Spenta",          "Avvio",       "Caricamento pellet", "Accensione",
      "Lavoro",          "Pulizia braciere", "Pulizia finale", "Standby",
      "Allarme in corso", "Allarme memorizzato", "Allarme",
  };
  static constexpr uint32_t BOOT_SETTLE_MS = 1000;
  static constexpr uint32_t BUS_QUIET_MS = 50;
  static constexpr uint32_t BUS_WAIT_LIMIT_MS = 1500;
  static constexpr uint32_t GATE_SETTLE_MS = 2;
  static constexpr uint32_t MAX_GATE_START_MS = 7;
  static constexpr uint32_t REPLY_LIMIT_MS = 300;
  static constexpr uint32_t REPLY_QUIET_MS = 15;
  static constexpr uint32_t BETWEEN_REGISTERS_MS = 1000;
  static constexpr uint32_t BETWEEN_SCANS_MS = 8000;
  static constexpr std::array<Request, 2> CONSOLE_TRACE_REQUESTS{{{0x00, 0x21}, {0x00, 0x58}}};
  static constexpr std::array<Request, 3> FLUE_TRACE_REQUESTS{{{0x00, 0x21}, {0x00, 0x3E}, {0x00, 0x5A}}};
  static constexpr std::array<Request, 4> COMMAND_PROFILE_REQUESTS{{
      {0x00, 0x21}, {0x00, 0xE8}, {0x00, 0x02}, {0x00, 0x5A},
  }};
  static constexpr std::array<Request, 5> LIVE_DIAGNOSTIC_REQUESTS{{
      {0x00, 0x21}, {0x00, 0x34}, {0x00, 0x42}, {0x00, 0x33}, {0x00, 0x5A},
  }};
  static constexpr std::array<Request, 7> COMBUSTION_REQUESTS{{
      {0x00, 0x34}, {0x00, 0x42}, {0x00, 0x37}, {0x00, 0xA5}, {0x00, 0x0D}, {0x00, 0x02}, {0x00, 0x33},
  }};
  static constexpr Request ROOM_FAN_P5_REQUEST{0x20, 0x14};
  static constexpr uint8_t ROOM_FAN_P5_225V = 33;
  static constexpr uint32_t COMBUSTION_DURATION_MS = 120000;
  static constexpr std::array<uint8_t, 4> NATIVE_OFF_FRAME{0x80, 0xE8, 0xAA, 0x12};
  static constexpr std::array<uint8_t, 4> NATIVE_ON_FRAME{0x80, 0xE8, 0x55, 0xBD};
  static constexpr uint8_t HORUS_OFF_BASELINE = 0x08;
  static constexpr uint32_t NATIVE_TRANSITION_LIMIT_MS = 30000;
  static constexpr uint32_t NATIVE_MONITOR_LIMIT_MS = 2700000;
  static constexpr uint32_t CONSOLE_TRACE_DURATION_MS = 120000;
  static constexpr uint32_t FLUE_TRACE_DURATION_MS = 600000;
  static constexpr uint32_t COMMAND_PROFILE_DURATION_MS = 30000;
  static constexpr uint32_t LIVE_DIAGNOSTICS_DURATION_MS = 60000;
  static constexpr uint32_t CONSOLE_TRACE_POLL_MS = 500;

  bool console_trace_expired_(uint32_t now) {
    const uint32_t elapsed = now - this->console_trace_started_at_;
    switch (this->trace_mode_) {
      case TraceMode::CONSOLE:
        if (elapsed < CONSOLE_TRACE_DURATION_MS) return false;
        this->end_console_trace_("Traccia console conclusa");
        break;
      case TraceMode::FLUE:
        if (elapsed < FLUE_TRACE_DURATION_MS) return false;
        this->end_console_trace_("Confronto fumi concluso");
        break;
      case TraceMode::COMMAND_PROFILE:
        if (elapsed < COMMAND_PROFILE_DURATION_MS) return false;
        this->end_console_trace_("Verifica registro E8 conclusa");
        break;
      case TraceMode::LIVE_DIAGNOSTICS:
        if (elapsed < LIVE_DIAGNOSTICS_DURATION_MS) return false;
        this->end_console_trace_("Lettura registri conclusa");
        break;
      case TraceMode::EEPROM_PAGE:
        if (elapsed < LIVE_DIAGNOSTICS_DURATION_MS) return false;
        this->end_console_trace_("Lettura EEPROM scaduta");
        break;
    }
    return true;
  }

  const Request &trace_request_() const {
    switch (this->trace_mode_) {
      case TraceMode::FLUE: return FLUE_TRACE_REQUESTS[this->read_index_];
      case TraceMode::COMMAND_PROFILE: return COMMAND_PROFILE_REQUESTS[this->read_index_];
      case TraceMode::LIVE_DIAGNOSTICS: return LIVE_DIAGNOSTIC_REQUESTS[this->read_index_];
      case TraceMode::EEPROM_PAGE: return this->eeprom_request_;
      case TraceMode::CONSOLE: default: return CONSOLE_TRACE_REQUESTS[this->read_index_];
    }
  }

  Request current_request_() const {
    if (this->console_trace_) return this->trace_request_();
    if (this->native_test_ == NativeTest::CHECK_E8 || this->native_test_ == NativeTest::VERIFY_E8)
      return COMMAND_PROFILE_REQUESTS[1];
    if (this->native_test_ == NativeTest::VERIFY_FLUE) return COMMAND_PROFILE_REQUESTS[3];
    switch (this->setting_test_) {
      case SettingTest::CHECK_FAN_P5:
      case SettingTest::VERIFY_FAN_P5: return ROOM_FAN_P5_REQUEST;
      case SettingTest::CHECK_SETTING:
      case SettingTest::VERIFY_SETTING:
      case SettingTest::WRITE: return this->setting_request_;
      case SettingTest::CHECK_STATE:
      case SettingTest::CHECK_STATE_BEFORE_WRITE:
      case SettingTest::VERIFY_STATE: return this->requests_[0];
      case SettingTest::INACTIVE: break;
    }
    if (this->dashboard_.active()) return this->dashboard_.request();
    if (this->read_index_ >= this->requests_.size()) {
      return COMBUSTION_REQUESTS[this->read_index_ - this->requests_.size()];
    }
    return this->requests_[this->read_index_];
  }

  void start_pending_action_() {
    const auto action = this->pending_action_;
    this->pending_action_ = ManualAction::NONE;
    this->stop();
    bool started = false;
    switch (action) {
      case ManualAction::ON: started = this->start_native_test(NativeCommand::ON, *this->manual_result_); break;
      case ManualAction::OFF: started = this->start_native_test(NativeCommand::OFF, *this->manual_result_); break;
      case ManualAction::POWER: started = this->start_setting_test(UserSetting::POWER, this->pending_target_, *this->manual_result_); break;
      case ManualAction::SETPOINT: started = this->start_setting_test(UserSetting::SETPOINT, this->pending_target_, *this->manual_result_); break;
      case ManualAction::NONE: break;
    }
    if (!started) this->manual_result_->publish_state("Comando non disponibile");
  }

  void publish_state_(bool valid, uint8_t value) {
    this->release_state_valid_ = valid && value < std::size(STATES);
    if (!this->release_state_valid_) {
      char unknown[40] = "Sconosciuto";
      if (valid) std::snprintf(unknown, sizeof(unknown), "Sconosciuto (%u)", value);
      this->state_->publish_state(unknown);
      this->alarm_->publish_state("Indeterminato");
    } else {
      this->state_->publish_state(STATES[value]);
      this->alarm_->publish_state(value >= 8 ? STATES[value] : "Nessuna indicazione nello stato");
    }
  }

  const std::array<uint8_t, 4> &native_frame_() const {
    return this->native_command_ == NativeCommand::ON ? NATIVE_ON_FRAME : NATIVE_OFF_FRAME;
  }

  bool line_idle_() const { return (gpio_get_level(GPIO_NUM_4) != 0) == this->rx_idle_high_; }

  void wait_for_idle_(esphome::uart::UARTComponent &port, uint32_t now) {
    if (static_cast<int32_t>(now - this->not_before_) < 0) return;
    bool traffic = !this->line_idle_();
    uint8_t discarded;
    for (size_t i = 0; i < 128 && port.available() && port.read_byte(&discarded); ++i) traffic = true;
    if (traffic) {
      this->clear_to_send_ = false;
    } else if (!this->clear_to_send_) {
      this->clear_to_send_ = true;
      this->quiet_since_ = now;
    } else if (now - this->quiet_since_ >= BUS_QUIET_MS) {
      this->received_ = 0;
      this->phase_since_ = now;
      if (this->trigger_tx_window_) {
        // IO3 supplies the RX pull-up. Re-arm the monostable with a low-high edge.
        this->gate_->turn_off();
        this->phase_ = Phase::PREPARE_GATE;
      } else {
        this->phase_ = Phase::GATE;
        if (!this->passive_rx_) this->gate_->turn_on();
      }
      return;
    }
    if (now - this->not_before_ >= BUS_WAIT_LIMIT_MS)
      this->finish_(now, false, "Linea occupata");
  }

  void receive_(esphome::uart::UARTComponent &port, uint32_t now, const Request &request) {
    if (now - this->phase_since_ >= REPLY_LIMIT_MS) {
      this->finish_(now, false, "Timeout o eco incompleta");
      return;
    }
    uint8_t byte;
    while (port.available() && port.read_byte(&byte)) {
      if (this->received_ == this->frame_.size()) {
        this->finish_(now, false, "Byte aggiuntivi");
        return;
      }
      if (this->received_ < request.size() && byte != request[this->received_]) {
        this->finish_(now, false, "Eco non corrispondente");
        return;
      }
      this->frame_[this->received_++] = byte;
      this->last_byte_ = now;
    }
    if (this->received_ != this->frame_.size() || now - this->last_byte_ < REPLY_QUIET_MS) return;
    const uint8_t expected = static_cast<uint8_t>(request[0] + request[1] + this->frame_[3]);
    if (this->frame_[2] != expected || !this->line_idle_()) {
      this->finish_(now, false, "Checksum o livello di riposo errato");
      return;
    }
    this->finish_(now, true, "Risposta valida");
  }

  void finish_(uint32_t now, bool valid, const char *detail) {
    if (!this->passive_rx_) this->gate_->turn_off();
    this->clear_to_send_ = false;
    this->phase_ = Phase::IDLE;
    const uint8_t value = this->frame_[3];
    if (this->native_test_ != NativeTest::INACTIVE) {
      this->finish_native_read_(now, valid, value, detail);
      return;
    }
    if (this->setting_test_ != SettingTest::INACTIVE) {
      this->finish_setting_test_(now, valid, value, detail);
      return;
    }
    if (this->console_trace_) {
      this->finish_console_read_(now, valid, value, detail);
      return;
    }
    if (this->dashboard_.active()) {
      const bool more = this->dashboard_.finish_read(now, valid, value);
      this->not_before_ = now + (more ? CONSOLE_TRACE_POLL_MS : BETWEEN_SCANS_MS);
      return;
    }
    if (this->analysis_collecting_ && this->read_index_ >= this->requests_.size()) {
      this->finish_combustion_read_(now, valid, value);
      return;
    }
    if (this->analysis_result_ && this->read_index_ == 0) this->analysis_collecting_ = true;
    if (this->analysis_collecting_) this->analysis_base_values_[this->read_index_] = valid ? value : -1;
    const auto request = this->current_request_();
    char message[100];
    if (valid) {
      std::snprintf(message, sizeof(message), "%s [%02X:%02X] = %u", detail, request[0], request[1], value);
      ESP_LOGD("n100", "%s", message);
    } else {
      std::snprintf(message, sizeof(message), "%s [%02X:%02X]", detail, request[0], request[1]);
      ESP_LOGW("n100", "%s", message);
    }
    this->link_->publish_state(valid && this->manual_result_ ? "Comunicante" : message);

    if (this->read_index_ == 0) {
      this->publish_state_(valid, value);
      this->dashboard_.update_stove_state(valid, value);
    } else {
      // Restrict plausible ranges to the documented N100 reference profile.
      float decoded = NAN;
      if (valid) {
        switch (this->read_index_) {
          case 1: if (value <= 120) decoded = value * 0.5f; break;
          case 2: decoded = value; break;
          case 3: if (value <= 5) decoded = value; break;
          case 4: {
            const float setpoint = value * this->setpoint_step_;
            if (setpoint >= 7.0f && setpoint <= 40.0f) decoded = setpoint;
            break;
          }
        }
      }
      this->measurements_[this->read_index_ - 1]->publish_state(decoded);
    }

    ++this->read_index_;
    if (!this->extended_ || this->read_index_ == this->requests_.size()) {
      if (this->analysis_collecting_) {
        this->not_before_ = now + CONSOLE_TRACE_POLL_MS;
      } else {
        this->read_index_ = 0;
        this->not_before_ = now + (this->dashboard_.begin_cycle() ? CONSOLE_TRACE_POLL_MS : BETWEEN_SCANS_MS);
      }
    } else {
      this->not_before_ = now + BETWEEN_REGISTERS_MS;
    }
  }

  void finish_combustion_read_(uint32_t now, bool valid, uint8_t value) {
    const auto index = this->read_index_ - this->requests_.size();
    this->analysis_extra_values_[index] = valid ? value : -1;
    ++this->read_index_;
    if (index + 1 < COMBUSTION_REQUESTS.size()) {
      this->not_before_ = now + CONSOLE_TRACE_POLL_MS;
      return;
    }
    const auto elapsed = now - this->analysis_started_at_;
    const auto &base = this->analysis_base_values_;
    const auto &extra = this->analysis_extra_values_;
    char message[180];
    std::snprintf(message, sizeof(message),
                  "%lu ms | 00:21=%d 00:01=%d 00:5A=%d 20:7F=%d 20:7D=%d 00:34=%d 00:42=%d 00:37=%d 00:A5=%d 00:0D=%d 00:02=%d 00:33=%d",
                  static_cast<unsigned long>(elapsed), base[0], base[1], base[2], base[3], base[4],
                  extra[0], extra[1], extra[2], extra[3], extra[4], extra[5], extra[6]);
    this->analysis_result_->publish_state(message);
    this->read_index_ = 0;
    this->analysis_collecting_ = false;
    if (elapsed >= COMBUSTION_DURATION_MS) this->finish_analysis_("Analisi combustione conclusa");
    this->not_before_ = now + (this->analysis_result_ ? 1500u : BETWEEN_SCANS_MS);
  }

  void finish_analysis_(const char *detail) {
    this->analysis_result_->publish_state(detail);
    this->analysis_result_ = nullptr;
    this->analysis_collecting_ = false;
  }

  void finish_console_read_(uint32_t now, bool valid, uint8_t value, const char *detail) {
    if (this->trace_mode_ == TraceMode::EEPROM_PAGE) {
      auto &address = this->eeprom_request_[1];
      const bool last_cell = (address & 0x0F) == 0x0F;
      char message[64];
      std::snprintf(message, sizeof(message), "%s20:%02X = %d", last_cell ? "Lettura EEPROM conclusa | " : "",
                    static_cast<unsigned>(address), valid ? value : -1);
      if (last_cell) {
        this->end_console_trace_(message);
      } else {
        this->publish_trace_(message);
        ++address;
        this->not_before_ = now + CONSOLE_TRACE_POLL_MS;
      }
      return;
    }
    if (!valid) {
      char message[100];
      const auto &request = this->trace_request_();
      std::snprintf(message, sizeof(message), "Traccia interrotta: %s [%02X:%02X]", detail,
                    static_cast<unsigned>(request[0]), static_cast<unsigned>(request[1]));
      this->end_console_trace_(message);
      return;
    }
    int &last = this->console_values_[this->read_index_];
    const bool changed = last != value;
    last = value;
    const auto elapsed = static_cast<unsigned long>(now - this->console_trace_started_at_);
    char message[100];
    if (this->trace_mode_ == TraceMode::LIVE_DIAGNOSTICS) {
      ++this->read_index_;
      if (this->read_index_ == LIVE_DIAGNOSTIC_REQUESTS.size()) {
        this->read_index_ = 0;
        std::snprintf(message, sizeof(message), "%lu ms | Stato %d | RAM 34 = %d | RAM 42 = %d | RAM 33 = %d | RAM 5A = %d",
                      elapsed, this->console_values_[0], this->console_values_[1], this->console_values_[2],
                      this->console_values_[3], this->console_values_[4]);
        this->publish_trace_(message);
      }
    } else if (this->trace_mode_ == TraceMode::COMMAND_PROFILE) {
      ++this->read_index_;
      if (this->read_index_ == COMMAND_PROFILE_REQUESTS.size()) {
        this->read_index_ = 0;
        std::snprintf(message, sizeof(message), "%lu ms | Stato %d | RAM E8 = 0x%02X | RAM 02 = %d | RAM 5A = %d",
                      elapsed, this->console_values_[0], static_cast<unsigned>(this->console_values_[1]),
                      this->console_values_[2], this->console_values_[3]);
        this->publish_trace_(message);
      }
    } else if (this->trace_mode_ == TraceMode::FLUE) {
      ++this->read_index_;
      if (this->read_index_ == FLUE_TRACE_REQUESTS.size()) {
        this->read_index_ = 0;
        std::snprintf(message, sizeof(message), "%lu ms | Stato %d | RAM 3E = %d | RAM 5A = %d",
                      elapsed, this->console_values_[0], this->console_values_[1], this->console_values_[2]);
        this->publish_trace_(message);
      }
    } else {
      if (changed && this->console_values_[0] >= 0 && this->console_values_[1] >= 0) {
        std::snprintf(message, sizeof(message), "%lu ms | Stato %d | RAM 58 = 0x%02X",
                      elapsed, this->console_values_[0], static_cast<unsigned>(this->console_values_[1]));
        this->publish_trace_(message);
      }
      this->read_index_ = 1 - this->read_index_;
    }
    this->not_before_ = now + CONSOLE_TRACE_POLL_MS;
  }

  void publish_trace_(const char *message) {
    ESP_LOGI("n100_console", "%s", message);
    this->console_trace_->publish_state(message);
  }

  void end_console_trace_(const char *detail) {
    auto *result = this->console_trace_;
    this->console_trace_ = nullptr;
    this->stop();
    result->publish_state(detail);
  }

  void receive_native_write_(esphome::uart::UARTComponent &port, uint32_t now) {
    uint8_t byte;
    for (size_t i = 0; i < 128 && port.available() && port.read_byte(&byte); ++i) {
      if (this->received_ < this->native_reply_.size()) {
        this->native_reply_[this->received_++] = byte;
      } else {
        this->native_extra_ = true;
      }
      this->last_byte_ = now;
    }
    const auto &frame = this->native_frame_();
    if (now - this->phase_since_ < REPLY_LIMIT_MS &&
        (this->received_ < frame.size() || now - this->last_byte_ < REPLY_QUIET_MS))
      return;
    const bool echo = this->received_ >= frame.size() &&
                      std::equal(frame.begin(), frame.end(), this->native_reply_.begin());
    const char *name = this->native_command_ == NativeCommand::ON ? "ON" : "OFF";
    char message[100];
    if (echo && this->received_ == this->native_reply_.size() && !this->native_extra_) {
      std::snprintf(message, sizeof(message), "%s inviato una volta | eco valida | byte aggiuntivi %02X %02X",
                    name, static_cast<unsigned>(this->native_reply_[4]), static_cast<unsigned>(this->native_reply_[5]));
    } else {
      std::snprintf(message, sizeof(message), "%s inviato una volta | eco %s | byte ricevuti %u%s",
                    name, echo ? "valida" : "incerta", static_cast<unsigned>(this->received_),
                    this->native_extra_ ? "+" : "");
    }
    this->native_result_->publish_state(message);
    this->native_test_ = NativeTest::VERIFY_E8;
    this->clear_to_send_ = false;
    this->phase_ = Phase::IDLE;
    this->not_before_ = now;
  }

  void finish_native_read_(uint32_t now, bool valid, uint8_t value, const char *detail) {
    if (!valid) {
      char message[100];
      const auto &request = this->current_request_();
      std::snprintf(message, sizeof(message), "%s: %s [%02X:%02X]",
                    this->native_sent_ ? "Esito indeterminato dopo l'invio" : "Annullata prima dell'invio", detail,
                    static_cast<unsigned>(request[0]), static_cast<unsigned>(request[1]));
      this->end_native_test_(message);
      return;
    }
    switch (this->native_test_) {
      case NativeTest::CHECK_E8:
        if ((this->native_command_ != NativeCommand::OFF || this->manual_result_) && value != HORUS_OFF_BASELINE) {
          this->end_native_test_("Annullata: E8 diverso dal valore a riposo verificato");
          return;
        }
        if (value == NATIVE_ON_FRAME[2] || value == NATIVE_OFF_FRAME[2] || value == 0xFF) {
          this->end_native_test_("Annullata: valore E8 iniziale non valido o comando in corso");
          return;
        }
        this->native_initial_e8_ = value;
        this->native_test_ = NativeTest::CHECK_STATE;
        break;
      case NativeTest::CHECK_STATE: {
        const uint8_t expected = this->native_command_ == NativeCommand::OFF ? 4 : 0;
        if (value != expected) {
          this->end_native_test_(expected == 4 ? "Annullata: la stufa non risulta in Lavoro"
                                              : "Annullata: la stufa non risulta spenta");
          return;
        }
        char message[100];
        std::snprintf(message, sizeof(message), "Stato iniziale %u | RAM E8 = 0x%02X",
                      static_cast<unsigned>(value), static_cast<unsigned>(this->native_initial_e8_));
        this->native_result_->publish_state(message);
        this->native_state_checked_at_ = now;
        this->native_test_ = NativeTest::WRITE;
        break;
      }
      case NativeTest::VERIFY_E8:
        this->native_last_e8_ = value;
        this->native_test_ = NativeTest::VERIFY_STATE;
        break;
      case NativeTest::VERIFY_STATE:
        if (this->native_command_ == NativeCommand::OFF_PROBE) {
          this->finish_off_probe_(now, value);
          return;
        }
        this->native_observed_state_ = value;
        this->native_test_ = NativeTest::VERIFY_FLUE;
        break;
      case NativeTest::VERIFY_FLUE:
        this->finish_native_cycle_sample_(now, value);
        return;
      case NativeTest::INACTIVE:
      case NativeTest::WRITE:
        this->end_native_test_("Esito indeterminato: fase inattesa");
        return;
    }
    this->not_before_ = now;
  }

  void finish_off_probe_(uint32_t now, uint8_t state) {
    char message[100];
    std::snprintf(message, sizeof(message), "Verifica %u | Stato %u | RAM E8 = 0x%02X",
                  static_cast<unsigned>(++this->native_samples_), static_cast<unsigned>(state),
                  static_cast<unsigned>(this->native_last_e8_));
    this->native_result_->publish_state(message);
    if (state != 0) {
      this->end_native_test_("Anomalia: dopo l'invio lo stato non e OFF");
      return;
    }
    if (this->native_samples_ == 4) {
      this->end_native_test_("Verifica OFF terminata: stato 0 in tutte le riletture");
      return;
    }
    this->native_test_ = NativeTest::VERIFY_E8;
    this->not_before_ = now + 500;
  }

  void finish_native_cycle_sample_(uint32_t now, uint8_t flue) {
    const uint8_t state = this->native_observed_state_;
    const auto elapsed = now - this->native_sent_at_;
    char message[120];
    std::snprintf(message, sizeof(message), "%lu s | Stato %u | RAM E8 = 0x%02X | Fumi %u C",
                  static_cast<unsigned long>(elapsed / 1000), static_cast<unsigned>(state),
                  static_cast<unsigned>(this->native_last_e8_), static_cast<unsigned>(flue));
    ESP_LOGI("n100_cycle", "%s", message);
    if (this->manual_result_) {
      this->publish_state_(true, state);
      this->measurements_[1]->publish_state(flue);
      this->link_->publish_state("Comunicante");
    } else {
      this->native_result_->publish_state(message);
    }

    const bool starting = this->native_command_ == NativeCommand::ON;
    const bool transition = starting ? state >= 1 && state <= 3 : state == 6;
    const bool reached = state == (starting ? 4 : 0);
    const bool waiting = starting ? state == 0 : state == 4 || state == 5;
    // Require at least one observation of normal ignition or final cleaning before accepting the target state.
    if (reached && this->native_transition_seen_) {
      std::snprintf(message, sizeof(message), "Osservata: %s | fumi %u C",
                    starting ? "Accensione fino a Lavoro" : "Pulizia finale fino a Spenta", static_cast<unsigned>(flue));
      this->end_native_test_(message);
      return;
    }
    if (reached || (!transition && (!waiting || this->native_transition_seen_))) {
      std::snprintf(message, sizeof(message), "Esito indeterminato: stato %u fuori dalla sequenza attesa",
                    static_cast<unsigned>(state));
      this->end_native_test_(message);
      return;
    }
    this->native_transition_seen_ |= transition;
    if (!this->native_transition_seen_ && elapsed >= NATIVE_TRANSITION_LIMIT_MS) {
      this->end_native_test_("Esito indeterminato: nessuna transizione entro 30 s");
      return;
    }
    this->native_test_ = NativeTest::VERIFY_E8;
    this->not_before_ = now + (this->native_transition_seen_ ? 2000 : 500);
  }

  void end_native_test_(const char *detail) {
    auto *result = this->native_result_;
    this->native_test_ = NativeTest::INACTIVE;
    this->native_result_ = nullptr;
    this->stop();
    result->publish_state(detail);
  }

  void receive_setting_write_(esphome::uart::UARTComponent &port, uint32_t now) {
    uint8_t byte;
    for (size_t i = 0; i < 128 && port.available() && port.read_byte(&byte); ++i) {
      if (this->received_ < this->test_frame_.size()) {
        this->write_echo_matches_ &= (byte == this->test_frame_[this->received_]);
        ++this->received_;
      }
    }
    if (now - this->phase_since_ < 180) return;
    this->write_echo_matches_ &= (this->received_ == this->test_frame_.size());
    this->setting_test_result_->publish_state(
        this->write_echo_matches_ ? "Invio unico eseguito: eco valida" : "Invio unico eseguito: eco incerta");
    // A read-back determines the result even if the write echo was lost.
    this->setting_test_ = SettingTest::VERIFY_SETTING;
    this->clear_to_send_ = false;
    this->phase_ = Phase::IDLE;
    this->not_before_ = now;
  }

  void prepare_setting_test_(UserSetting setting, uint8_t address, float target, uint8_t data, uint8_t expected,
                             esphome::text_sensor::TextSensor &result) {
    this->arm(false);
    this->setting_test_ = SettingTest::CHECK_STATE;
    this->setting_under_test_ = setting;
    this->setting_request_ = {0x20, address};
    this->test_target_ = target;
    this->setting_sent_ = false;
    this->test_expected_raw_ = expected;
    this->test_frame_ = {0xA0, address, data, static_cast<uint8_t>(0xA0 + address + data)};
    this->setting_test_result_ = &result;
    result.publish_state("In verifica: stato e valore iniziale");
  }

  bool setting_requires_fresh_state_() const {
    return this->manual_result_ || this->setting_under_test_ == UserSetting::ROOM_FAN_P1;
  }

  void finish_setting_test_(uint32_t now, bool valid, uint8_t value, const char *detail) {
    if (!valid) {
      char message[100];
      std::snprintf(message, sizeof(message), "%s: %s", this->setting_sent_ ? "Esito indeterminato" : "Annullata", detail);
      this->end_setting_test_(message);
      return;
    }
    switch (this->setting_test_) {
      case SettingTest::CHECK_STATE:
        if (value != 0 && !(this->manual_result_ && value == 4)) {
          this->end_setting_test_(this->manual_result_ ? "Annullata: regolazione disponibile in Spenta o Lavoro"
                                                       : "Annullata: la stufa non risulta spenta");
          return;
        }
        this->setting_initial_state_ = value;
        this->setting_state_checked_at_ = now;
        this->setting_test_ = SettingTest::CHECK_SETTING;
        break;
      case SettingTest::CHECK_SETTING:
        if (this->manual_result_ && value == this->test_frame_[2]) {
          this->end_setting_test_("Gia al valore richiesto");
          return;
        }
        if (this->manual_result_ ? !this->plausible_current_setting_(value) : value != this->test_expected_raw_) {
          this->end_setting_test_(this->manual_result_ ? "Annullata: valore iniziale fuori intervallo"
                                                       : "Annullata: valore iniziale diverso da quello atteso");
          return;
        }
        if (this->setting_under_test_ == UserSetting::ROOM_FAN_P1) {
          this->setting_test_ = SettingTest::CHECK_FAN_P5;
        } else if (this->manual_result_) {
          this->setting_test_ = SettingTest::CHECK_STATE_BEFORE_WRITE;
        } else {
          this->setting_test_ = SettingTest::WRITE;
        }
        break;
      case SettingTest::CHECK_FAN_P5:
        if (value != ROOM_FAN_P5_225V) {
          this->end_setting_test_("Annullata: Aria P5 diversa da 225 V");
          return;
        }
        this->setting_test_ = SettingTest::CHECK_STATE_BEFORE_WRITE;
        break;
      case SettingTest::CHECK_STATE_BEFORE_WRITE:
        if (value != this->setting_initial_state_) {
          this->end_setting_test_("Annullata: lo stato e cambiato prima della scrittura");
          return;
        }
        this->setting_state_checked_at_ = now;
        this->setting_test_ = SettingTest::WRITE;
        break;
      case SettingTest::VERIFY_SETTING:
        if (value != this->test_frame_[2]) {
          this->end_setting_test_("Esito negativo: valore riletto diverso da quello richiesto");
          return;
        }
        if (this->setting_under_test_ == UserSetting::ROOM_FAN_P1) {
          this->setting_test_ = SettingTest::VERIFY_FAN_P5;
          break;
        }
        this->setting_test_ = SettingTest::VERIFY_STATE;
        break;
      case SettingTest::VERIFY_FAN_P5:
        if (value != ROOM_FAN_P5_225V) {
          this->end_setting_test_("Anomalia: dopo la scrittura Aria P5 non risulta a 225 V");
          return;
        }
        this->setting_test_ = SettingTest::VERIFY_STATE;
        break;
      case SettingTest::VERIFY_STATE: {
        if (!this->manual_result_ && value != 0) {
          this->end_setting_test_("Anomalia: dopo la scrittura lo stato non e OFF");
          return;
        }
        if (this->setting_under_test_ == UserSetting::ROOM_FAN_P1) {
          this->end_setting_test_("Confermata: Aria P1 190 V, Aria P5 225 V, stufa spenta");
          return;
        }
        char message[100];
        const char *name = this->setting_under_test_ == UserSetting::POWER ? "potenza" : "setpoint";
        if (this->manual_result_) {
          const char *state = value < std::size(STATES) ? STATES[value] : "Sconosciuto";
          std::snprintf(message, sizeof(message), "Confermata: %s %g | Stato: %s", name, this->test_target_, state);
        } else {
          std::snprintf(message, sizeof(message), "Confermata: %s %g, stufa spenta", name, this->test_target_);
        }
        this->end_setting_test_(message);
        return;
      }
      case SettingTest::INACTIVE:
      case SettingTest::WRITE:
        this->end_setting_test_("Esito indeterminato: fase inattesa");
        return;
    }
    this->not_before_ = now;
  }

  void end_setting_test_(const char *detail) {
    auto *result = this->setting_test_result_;
    this->setting_test_ = SettingTest::INACTIVE;
    this->setting_test_result_ = nullptr;
    this->stop();
    result->publish_state(detail);
  }

  bool plausible_current_setting_(uint8_t value) const {
    if (this->setting_under_test_ == UserSetting::POWER) return value >= 1 && value <= 5;
    const float temperature = value * this->setpoint_step_;
    return temperature >= 7.0f && temperature <= 40.0f;
  }

  std::array<Request, 5> requests_{{
      {{0x00, 0x21}}, {{0x00, 0x01}}, {{0x00, 0x3E}}, {{0x20, 0x89}}, {{0x20, 0x8B}},
  }};
  Phase phase_{Phase::IDLE};
  bool passive_rx_{false};
  bool trigger_tx_window_{false};
  bool rx_idle_high_{true};
  float setpoint_step_{1.0f};
  bool armed_{false};
  bool extended_{false};
  bool ota_locked_{false};
  bool initial_state_published_{false};
  bool clear_to_send_{false};
  bool release_state_valid_{false};
  ManualAction pending_action_{ManualAction::NONE};
  float pending_target_{0.0f};
  uint8_t read_index_{0};
  size_t received_{0};
  uint32_t not_before_{0};
  uint32_t quiet_since_{0};
  uint32_t phase_since_{0};
  uint32_t last_byte_{0};
  uint32_t console_trace_started_at_{0};
  TraceMode trace_mode_{TraceMode::CONSOLE};
  Request eeprom_request_{0x20, 0x00};
  std::array<int, LIVE_DIAGNOSTIC_REQUESTS.size()> console_values_{};
  SettingTest setting_test_{SettingTest::INACTIVE};
  UserSetting setting_under_test_{UserSetting::POWER};
  Request setting_request_{0x20, 0x00};
  std::array<uint8_t, 4> test_frame_{};
  uint8_t test_expected_raw_{0};
  float test_target_{0.0f};
  bool power_test_used_{false};
  bool write_echo_matches_{false};
  bool setting_sent_{false};
  bool fan_p1_write_sent_{false};
  uint8_t setting_initial_state_{0};
  uint32_t setting_state_checked_at_{0};
  NativeTest native_test_{NativeTest::INACTIVE};
  NativeCommand native_command_{NativeCommand::OFF_PROBE};
  std::array<bool, 3> native_used_{};
  bool native_sent_{false};
  bool native_extra_{false};
  bool native_transition_seen_{false};
  uint8_t native_initial_e8_{0};
  uint8_t native_last_e8_{0};
  uint8_t native_observed_state_{0};
  uint8_t native_samples_{0};
  uint32_t native_state_checked_at_{0};
  uint32_t native_sent_at_{0};
  std::array<uint8_t, 6> native_reply_{};
  std::array<uint8_t, 4> frame_{};
  esphome::output::BinaryOutput *gate_{nullptr};
  esphome::text_sensor::TextSensor *state_{nullptr};
  esphome::text_sensor::TextSensor *alarm_{nullptr};
  esphome::text_sensor::TextSensor *console_trace_{nullptr};
  esphome::text_sensor::TextSensor *setting_test_result_{nullptr};
  esphome::text_sensor::TextSensor *native_result_{nullptr};
  esphome::text_sensor::TextSensor *link_{nullptr};
  esphome::text_sensor::TextSensor *manual_result_{nullptr};
  esphome::text_sensor::TextSensor *analysis_result_{nullptr};
  uint32_t analysis_started_at_{0};
  bool analysis_collecting_{false};
  std::array<int, 5> analysis_base_values_{};
  std::array<int, COMBUSTION_REQUESTS.size()> analysis_extra_values_{};
  std::array<esphome::sensor::Sensor *, 4> measurements_{};
  VertigoTelemetry dashboard_;
};

static Reader reader;

}  // namespace micronova_diag
