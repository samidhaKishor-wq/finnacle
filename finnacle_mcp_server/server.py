"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import json
import logging
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.


class GetMyExpenseClaimsInput(BaseModel):
    """The checked input of get_my_expense_claims. No fields: the tool takes no parameters."""
    pass


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the expense claims of the employee who is asking.

    This tool takes no input. The system identifies who is asking.

    Returns: a JSON list of the asker's expense claims, newest expense first. Each claim has these fields:
    - claim_id: the claim's ID, like EXP-0033
    - employee_id: who filed the claim
    - expense_date: when the expense happened, as YYYY-MM-DD
    - vendor: where the money was spent
    - category: expense type (meal, local_conveyance, client_entertainment, etc.)
    - amount: cost in rupees, as an integer
    - status: approved, pending, or rejected
    - decided_by: who approved or rejected (empty string if pending)
    - submitted_on: when the claim was filed, as YYYY-MM-DD

    Returns an empty list if the employee has no claims.
    """
    import csv
    from pathlib import Path

    # Step 3: Read and validate the asker_id from meta
    asker_id = getattr(ctx.request_context.meta, "asker_id", None)
    if asker_id is None:
        raise ValueError("No asker provided in request meta")
    
    logger.info("get_my_expense_claims called by %s", asker_id)

    # Step 4: Set up CSV reading
    claims_file = Path(__file__).parent.parent / "data" / "expense_claims.csv"
    
    with open(claims_file, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        
        # Step 5: Filter claims by employee_id
        all_claims = list(reader)
        my_claims = [row for row in all_claims if row["employee_id"] == asker_id]
    
    # Step 6: Sort claims by expense_date descending
    sorted_claims = sorted(my_claims, key=lambda c: c["expense_date"], reverse=True)
    
    # Step 7: Convert amount to integer
    # Step 8: Handle decided_by empty value (keep as-is)
    result = []
    for claim in sorted_claims:
        result.append({
            "claim_id": claim["claim_id"],
            "employee_id": claim["employee_id"],
            "expense_date": claim["expense_date"],
            "vendor": claim["vendor"],
            "category": claim["category"],
            "amount": int(claim["amount"]),
            "status": claim["status"],
            "decided_by": claim["decided_by"],
            "submitted_on": claim["submitted_on"],
        })
    
    # Step 9: Return as JSON
    return json.dumps(result, ensure_ascii=False)
