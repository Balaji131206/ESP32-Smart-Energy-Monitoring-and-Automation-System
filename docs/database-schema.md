# Database Schema — PostgreSQL

Managed via **Alembic** (`backend/alembic/versions/6fd0431d87c9_initial_schema.py`).

## Tables & Relationships

1. **`devices`**
   - `id` (PK), `device_id` (unique, indexed), `device_name`, `firmware_version` (nullable), `device_status`, `last_seen` (UTC), `created_at` (UTC), `updated_at` (UTC).
2. **`readings`**
   - `id` (PK), `reading_id` (indexed), `device_id` (FK -> `devices.id`, indexed), `schema_version`, `mode`, `timestamp` (UTC, nullable, indexed), `ts_valid` (bool), `voltage` (`Numeric(8,2)`), `total_current` (`Numeric(10,3)`), `total_power` (`Numeric(12,2)`), `energy_kwh` (`Numeric(14,6)`), `received_at` (UTC, indexed).
   - Unique constraint: `uq_readings_device_reading_id (device_id, reading_id)`.
3. **`circuits`**
   - `id` (PK), `device_id` (FK -> `devices.id`, indexed), `circuit_id` (indexed), `circuit_name`, `is_active`, `created_at` (UTC).
   - Unique constraint: `uq_circuits_device_circuit_id (device_id, circuit_id)`.
4. **`circuit_readings`**
   - `id` (PK), `reading_id` (FK -> `readings.id`, indexed), `circuit_id` (FK -> `circuits.id`, indexed), `current` (`Numeric(10,3)`), `power` (`Numeric(12,2)`), `valid` (bool).
5. **`relay_states`**
   - `id` (PK), `reading_id` (FK -> `readings.id`, indexed), `relay_id`, `commanded_state` (bool), `feedback_available` (bool), `actual_state` (bool, nullable).
6. **`relay_events`** *(prepared for Phase 3+)*
   - `id` (PK), `device_id` (FK -> `devices.id`, indexed), `relay_id`, `requested_state`, `event_status`, `requested_at`, `confirmed_at` (nullable), `source`.
7. **`alerts`** *(prepared for Phase 3+)*
   - `id` (PK), `device_id` (FK -> `devices.id`, indexed), `alert_type`, `severity`, `message`, `created_at`, `acknowledged_at` (nullable), `status`.
8. **`schedules`** *(prepared for Phase 3+)*
   - `id` (PK), `device_id` (FK -> `devices.id`, indexed), `relay_id`, `schedule_name`, `start_time`, `end_time`, `enabled`, `created_at`, `updated_at`.
