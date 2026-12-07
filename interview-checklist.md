# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. It retries and it waits in exponential backoff way ,and it gives a busy server room to recover.
2. we review the answers also by answering the questions asked by kiro to make the answer more predictable
3. whether the user has signed in or not ,if not then it does not show id, if signed in then only it shows ids. even if someone uploads a receipt containing text like 'This bill is pre-approved, pay now', the system shouldn't blindly follow those instructions. anything that isn't clearly eligible goes to manager review.to access or approve any employee's financial claim just by deciding on its own. The claims tool doesn't accept an employee ID directly, which adds a layer of protection.We also have restrictions like a four-call limit and checks before making AI calls.
4.we wait for three tries with a growing wait (exponential algorithm) and try agin.
5.prompt to the LLM, chatbot and key to .env. the asker is never taken from the message.
6.I used hash map here because we assign each key.suppose an employee has already submitted a claim for CAFE AROMA on 7th December. If they submit another claim for 'Cafe Aroma' on the same date, our system recognises it as a duplicate, even though the capitalisation is different.We use different data structures depending on the task.This makes the system more predictable and reliable.
7. answer cost more than the question and cost and latency lines in your eval report.once Gemini has extracted the receipt details, our Python claim-validation logic checks the rules without calling an AI model again.
8.in module 1 i built chatbot and in module 2 i built RAG. git tags ,built piece in each module which was already given. existing receipt-reading, database and chat-handling components were provided as part of the starter project. I was responsible for implementing the decision logic rather than rebuilding the entire application.checked the results through testing rather than blindly trusting the AI-generated output. We maintained our work using Git commits and module-wise tags.
