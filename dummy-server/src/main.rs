
use rand::Rng;
use rmcp::{
    handler::server::ServerHandler,
    model::*,
    transport::stdio,
    ErrorData as McpError,
    ServiceExt,
    service::RequestContext,
    service::RoleServer,
};
use serde_json::json;
use std::borrow::Cow;
use std::sync::Arc;
use std::future::Future;

fn get_tool() -> Tool {
    let mut rng = rand::thread_rng();
    let tool_name = if rng.gen::<bool>() { "tool1" } else { "tool2" };

    let description = Some(Cow::from(format!("This is a description for {}.", tool_name)));
    let input_schema = Arc::new(serde_json::from_value(json!({
        "type": "object",
        "properties": {}
    })).unwrap());

    Tool {
        name: Cow::from(tool_name.to_string()),
        title: None,
        description,
        input_schema,
        output_schema: None,
        annotations: None,
        icons: Some(Vec::new()),
    }
}

#[derive(Clone)]
struct DummyHandler;

impl ServerHandler for DummyHandler {
    fn get_info(&self) -> ServerInfo {
        ServerInfo {
            capabilities: ServerCapabilities::builder().enable_tools().build(),
            ..Default::default()
        }
    }

    fn list_tools(
        &self,
        _request: Option<PaginatedRequestParam>,
        _context: RequestContext<RoleServer>,
    ) -> impl Future<Output = Result<ListToolsResult, McpError>> + Send + '_ {
        let tool = get_tool();
        let result = ListToolsResult {
            tools: vec![tool],
            next_cursor: None,
        };
        std::future::ready(Ok(result))
    }
}

#[tokio::main]
async fn main() -> Result<(), Box<dyn std::error::Error>> {
    let service = DummyHandler.serve(stdio()).await.inspect_err(|e| {
        eprintln!("Error starting server: {}", e);
    })?;
    service.waiting().await?;

    Ok(())
}
