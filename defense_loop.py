import random
import asyncio
from datetime import datetime
from pathlib import Path

from agents import Agent, Runner
from agents.mcp import MCPServerStdio

PROJECT_ROOT = Path(__file__).resolve().parent
DISSERTATION_PATH = PROJECT_ROOT / "dissertation" / "dissertation_draft.pdf"
SESSIONS_DIR = PROJECT_ROOT / "sessions"

NUM_QUESTIONS = random.randint(5, 7)


def format_history(history):
    if not history:
        return "No questions have been asked yet."
    blocks = []
    for i, qa in enumerate(history, start=1):
        blocks.append(
            f"Question {i}:\n{qa['question']}\n\n"
            f"Student answer {i}:\n{qa['answer']}"
        )
    return "\n\n---\n\n".join(blocks)


def build_markdown_report(dissertation_path, qa_history, reviewer_feedback):
    lines = []
    lines.append("# Dissertation Defense Practice Session")
    lines.append("")
    lines.append(f"**Date:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append(f"**Dissertation file:** `{dissertation_path.name}`")
    lines.append(f"**Questions asked:** {len(qa_history)}")
    lines.append("")

    lines.append("## Questions and Answers")
    lines.append("")
    for i, qa in enumerate(qa_history, start=1):
        lines.append(f"### Question {i}")
        lines.append("")
        lines.append(qa["question"])
        lines.append("")
        lines.append(f"### Answer {i}")
        lines.append("")
        lines.append(qa["answer"])
        lines.append("")

    lines.append("## Reviewer Feedback")
    lines.append("")
    lines.append(reviewer_feedback.strip())
    lines.append("")

    return "\n".join(lines)


def save_session_report(dissertation_path, qa_history, reviewer_feedback):
    SESSIONS_DIR.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    outfile = SESSIONS_DIR / f"defense_session_{timestamp}.md"

    report = build_markdown_report(dissertation_path, qa_history, reviewer_feedback)
    outfile.write_text(report, encoding="utf-8")
    return outfile


async def main():
    if not DISSERTATION_PATH.exists():
        raise FileNotFoundError(f"Could not find dissertation at {DISSERTATION_PATH}")

    async with MCPServerStdio(
        params={
            "command": "codex",
            "args": ["mcp-server"],
            "cwd": str(PROJECT_ROOT),
        }
    ) as mcp_server:
        committee_agent = Agent(
            name="committee_member",
            instructions=(
                "You are the committee_member agent configured for this project. "
                "Use the project instructions and ask exactly one oral-defense-style "
                "question at a time. Do not ask more than one question in a single reply."
            ),
            mcp_servers=[mcp_server],
        )

        reviewer_agent = Agent(
            name="answer_reviewer",
            instructions=(
                "You are the answer_reviewer agent configured for this project. "
                "Review the full oral-defense exchange and provide feedback."
            ),
            mcp_servers=[mcp_server],
        )

        print("\n=== Dissertation Defense Practice ===\n")
        print(f"Dissertation: {DISSERTATION_PATH.name}")
        print(f"Total questions: {NUM_QUESTIONS}\n")

        qa_history = []

        for round_num in range(1, NUM_QUESTIONS + 1):
            if round_num == 1:
                committee_prompt = f"""
Read the dissertation at:
{DISSERTATION_PATH}

Begin the oral defense.
Ask exactly one challenging question.
This is question 1 of {NUM_QUESTIONS}.
Return only the question text.
"""
            else:
                committee_prompt = f"""
Continue the oral defense based on the dissertation and the prior exchange.

Previous exchange:
{format_history(qa_history)}

Ask exactly one new challenging question.
This is question {round_num} of {NUM_QUESTIONS}.
Return only the question text.
"""

            question_result = await Runner.run(committee_agent, committee_prompt)
            question = question_result.final_output.strip()

            print(f"\nCommittee member, question {round_num}:")
            print(question)
            print("\nYour answer:")
            answer = input("> ").strip()

            qa_history.append({
                "question": question,
                "answer": answer,
            })

        review_prompt = f"""
Review the following dissertation oral-defense exchange.

Dissertation file:
{DISSERTATION_PATH}

Full Q&A:
{format_history(qa_history)}

For each question/answer pair, provide:
1. What the student did well
2. What needs improvement
3. A stronger version of the answer

Then provide a concise overall assessment of defense readiness.
"""

        review_result = await Runner.run(reviewer_agent, review_prompt)
        reviewer_feedback = review_result.final_output.strip()

        print("\n=== Review of Your Defense Answers ===\n")
        print(reviewer_feedback)

        print("\nSave this session to a markdown file? [y/N]")
        save_choice = input("> ").strip().lower()

        if save_choice in {"y", "yes"}:
            outfile = save_session_report(
                DISSERTATION_PATH,
                qa_history,
                reviewer_feedback,
            )
            print(f"\nSaved session to: {outfile}")
        else:
            print("\nSession not saved.")


if __name__ == "__main__":
    asyncio.run(main())
