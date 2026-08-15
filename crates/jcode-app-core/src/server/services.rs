//! In-process service handles for the shared server.
//!
//! These handles are intentionally thin at first. They establish ownership
//! boundaries without changing the wire protocol or moving behavior between
//! modules. Later refactors can grow the APIs here instead of threading the
//! server's raw storage layout through every runtime task.

pub(super) mod client;
