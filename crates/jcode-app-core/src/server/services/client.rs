//! Client-service state owned by the shared server runtime.

use super::super::debug::ClientConnectionInfo;
use std::collections::HashMap;
use std::sync::Arc;
use tokio::sync::RwLock;

/// Handle for connection accounting and the connected-client registry.
///
/// The handle is deliberately storage-shaped in this first extraction. It is
/// still useful because `ServerRuntime` now depends on one typed client
/// boundary, while later moves can add registration and cleanup methods here
/// without changing runtime construction again.
#[derive(Clone)]
pub(crate) struct ClientServiceHandle {
    client_count: Arc<RwLock<usize>>,
    connections: Arc<RwLock<HashMap<String, ClientConnectionInfo>>>,
}

impl ClientServiceHandle {
    pub(crate) fn new(
        client_count: Arc<RwLock<usize>>,
        connections: Arc<RwLock<HashMap<String, ClientConnectionInfo>>>,
    ) -> Self {
        Self {
            client_count,
            connections,
        }
    }

    pub(crate) fn count(&self) -> Arc<RwLock<usize>> {
        Arc::clone(&self.client_count)
    }

    pub(crate) async fn increment(&self) {
        *self.client_count.write().await += 1;
    }

    pub(crate) async fn decrement(&self) {
        *self.client_count.write().await -= 1;
    }

    pub(crate) fn connections(&self) -> Arc<RwLock<HashMap<String, ClientConnectionInfo>>> {
        Arc::clone(&self.connections)
    }
}
