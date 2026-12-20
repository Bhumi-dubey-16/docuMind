from mcp.server.mcpserver import MCPServer
import tools

server = MCPServer("documind")

@server.tool()
def get_leave_balance(emp_id: str, company_id: int) -> dict:
    """Get an employee's leave: total days, days used and days left. emp_id looks like E102."""
    return tools.get_leave_balance(emp_id, company_id)


@server.tool()
def get_employee(emp_id: str, company_id: int) -> dict:
    """Get an employee's name, email, phone and department. emp_id looks like E102."""
    return tools.get_employee(emp_id, company_id)


@server.tool()
def get_ticket_status(ticket_id: str, company_id: int) -> dict:
    """Get an IT ticket's issue, status and the employee who raised it. ticket_id looks like T205."""
    return tools.get_ticket_status(ticket_id, company_id)

if __name__ == "__main__":
    server.run()