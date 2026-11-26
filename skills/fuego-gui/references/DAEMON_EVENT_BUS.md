# Daemon UI integration — 2026-10-05

Use lib/services/daemon_manager.dart and lib/services/daemon_event_bus.dart in the actual Valise checkout. Current manager defaults are fuegod 18180, wallet proxy 18189 and swap daemon 18902; overrides and network mode matter. A running process is not proof of a healthy endpoint or a synced chain. Inspect health snapshots, proxy responses, errors and restart events in source.

Subscribe through the current event bus and dispose subscriptions with the widget/bloc. After network changes, invalidate domain state and quote data. Present process startup, disconnected, syncing, stale, error and healthy states accurately. Check failures with a service test and a widget test covering state transitions. Never print wallet credentials or full process environments.
