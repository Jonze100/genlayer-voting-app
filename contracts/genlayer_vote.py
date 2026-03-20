# { "Depends": "py-genlayer:test" }

from genlayer import *

class GenLayerVote(gl.Contract):
    yes_votes: u256
    no_votes: u256
    total_voters: u256
    has_voted: TreeMap[str, bool]
    winner: str

    def __init__(self):
        self.yes_votes = u256(0)
        self.no_votes = u256(0)
        self.total_voters = u256(0)
        self.winner = "Voting still open"

    @gl.public.write
    def vote(self, choice: str, reason: str) -> str:
        voter = gl.message.sender_address
        if self.has_voted.get(voter, False):
            return "You have already voted!"
        choice_check = gl.exec_prompt(
            f"Is '{choice}' either 'yes' or 'no'? Reply with only 'true' or 'false'."
        )
        if choice_check.strip().lower() == "false":
            return "Invalid choice! Please vote 'yes' or 'no'"
        reason_check = gl.exec_prompt(
            f"Is this a genuine reason for voting on whether GenLayer should be the future of AI blockchain: '{reason}'? Reply with only 'true' or 'false'."
        )
        if reason_check.strip().lower() == "false":
            return "Please provide a genuine reason for your vote!"
        if choice == "yes":
            self.yes_votes += u256(1)
        elif choice == "no":
            self.no_votes += u256(1)
        self.has_voted[voter] = True
        self.total_voters += u256(1)
        if self.yes_votes > self.no_votes:
            self.winner = "YES is winning!"
        elif self.no_votes > self.yes_votes:
            self.winner = "NO is winning!"
        else:
            self.winner = "It's a tie!"
        return f"Vote '{choice}' recorded! Reason accepted. Thank you for voting!"

    @gl.public.view
    def get_results(self) -> dict:
        return {
            "topic": "Should GenLayer be the future of AI blockchain?",
            "yes_votes": int(self.yes_votes),
            "no_votes": int(self.no_votes),
            "total_voters": int(self.total_voters),
            "current_winner": self.winner
        }

    @gl.public.view
    def get_topic(self) -> str:
        return "Should GenLayer be the future of AI blockchain?"
