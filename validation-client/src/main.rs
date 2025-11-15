
use anyhow::Result;
use rmcp::{
    transport::{TokioChildProcess},
    ServiceExt,
};
use tokio::process::Command;

#[tokio::main]
async fn main() -> Result<()> {
    let mut command = Command::new("cargo");
    command.arg("run").arg("-p").arg("dummy-server");

    let transport = TokioChildProcess::new(command)?;

    let service = ().serve(transport).await?;

    let list_tools_result = service.list_tools(Default::default()).await?;

    assert_eq!(list_tools_result.tools.len(), 1, "Expected exactly one tool to be returned");

    let tool = &list_tools_result.tools[0];
    let tool_name = tool.name.as_ref();

    assert!(
        tool_name == "tool1" || tool_name == "tool2",
        "Tool name was not one of the expected values"
    );

    println!("Validation successful: Received tool '{}'", tool_name);

    service.cancel().await?;
    Ok(())
}
