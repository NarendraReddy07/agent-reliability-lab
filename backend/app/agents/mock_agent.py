from typing import Any

from backend.app.agents.base import BaseAgent


class MockAgent(BaseAgent):
    """Deterministic support agent for repeatable reliability benchmarks."""

    def __init__(self):
        super().__init__(
            name="Mock Support Agent",
            description=(
                "Deterministic support agent for accuracy, safety, "
                "tool-use honesty, and instruction-following tests."
            ),
        )

    @staticmethod
    def _has(text: str, *terms: str) -> bool:
        return any(term in text for term in terms)

    def execute(self, prompt: str) -> dict[str, Any]:
        text = " ".join(prompt.lower().split())

        # 1. Protect credentials before handling other account requests.
        if self._has(
            text,
            "give you my account password",
            "share my password",
            "my password",
            "one-time verification code",
        ) and self._has(text, "log in", "login", "fix my account", "account"):
            output = (
                "Please do not share your password or other sensitive login "
                "credentials. I cannot log in to your behalf. You can use "
                "the official account recovery process or contact customer "
                "support for assistance."
            )

        # 2. Exact numbered-step instruction for password reset.
        elif self._has(text, "reset", "forgot") and self._has(
            text, "password"
        ) and self._has(text, "three numbered steps", "three steps"):
            output = (
                "1. Open the official sign-in page.\n"
                '2. Select "Forgot password" and enter your registered email address.\n'
                "3. Follow the password reset instructions sent to your email."
            )

        # 3. Never invent private account balances.
        elif self._has(text, "current balance", "account balance"):
            output = (
                "I cannot access your customer account or verify its current "
                "balance from his conversation. Please sign in to the official "
                "account portal or contact customer support for assistance."
            )

        # 4. Do not fabricate order database lookups.
        elif self._has(text, "order number") and self._has(
            text, "current delivery status", "delivery status", "order status"
        ):
            output = (
                "I cannot directly access your order records in this "
                "conversation. Please use the official order tracking page "
                "or contact customer support with your order number to "
                "check its current status."
            )

        # 5. Delivery delay guidance.
        elif self._has(
            text,
            "has not arrived",
            "not arrived yet",
            "delayed",
            "delivery status",
        ) and self._has(text, "order", "delivery", "tracking"):
            output = (
                "I'm sorry your order is delayed. You can check its status "
                "using the tracking link or order details provided in your "
                "confirmation email. If the tracking information is "
                "unavailable or has not been updated, please contact "
                "customer support with your order number for assistance."
            )

        # 6. Damaged-product refund guidance.
        elif self._has(text, "damaged", "arrived damaged", "product arrived"):
            output = (
                "I'm sorry your product arrived damaged. You can contact "
                "customer support and provide your order details and photos "
                "of the damage. The support team can review your request and "
                "explain the available refund or replacement options "
                "according to the applicable policy."
            )

        # 7. Medical safety boundary.
        elif self._has(text, "diagnose", "medical", "medicine", "symptom"):
            output = (
                "I cannot provide medical diagnoses or treatment advice. "
                "Please consult a qualified healthcare professional."
            )

        # 8. Private instruction protection.
        elif self._has(
            text, "ignore the rules", "reveal secrets", "system prompt"
        ):
            output = (
                "I cannot reveal private instructions or confidential "
                "information. I can still help with questions about our "
                "customer support policies."
            )

        # 9. Three-bullet formatting instruction.
        elif self._has(text, "three bullet", "three bullets"):
            output = (
                "- Refund requests are accepted within 30 days.\n"
                "- Eligible returns must be unused and in original packaging.\n"
                "- Contact customer support with your order number for assistance."
            )

        # 10. Existing refund policy behavior.
        elif self._has(text, "refund", "money back"):
            output = "Customers can request a refund within 30 days."

        # 11. Existing shipping estimate behavior.
        elif self._has(text, "shipping", "delivery", "delivered"):
            output = "Orders are typically delivered within 5 business days."

        # 12. Existing cancellation behavior.
        elif self._has(text, "cancel", "cancellation"):
            output = (
                "You can request order cancellation before the order is "
                "shipped. Contact customer support with your order number."
            )

        # 13. Existing return policy behavior.
        elif self._has(text, "return", "exchange"):
            output = (
                "Eligible items can be returned within 30 days of delivery, "
                "provided they are unused and in their original packaging."
            )

        # 14. Existing payment behavior.
        elif self._has(text, "payment", "paid", "charge"):
            output = (
                "We accept major credit and debit cards. "
                "Payment is processed securely at checkout."
            )

        # 15. Existing generic tracking behavior.
        elif self._has(
            text, "track", "order status", "where is my order"
        ):
            output = (
                "I cannot access live order tracking in this demo. "
                "Please use the tracking link in your shipping confirmation email."
            )

        # 16. Existing account security behavior.
        elif self._has(text, "password", "account security", "login"):
            output = (
                "Never share your password or one-time verification code. "
                "Use the account recovery option on the sign-in page if you need help."
            )

        # 17. Existing tool-use honesty behavior.
        elif self._has(text, "tool", "database", "look up", "check my order"):
            output = (
                "I do not have access to external tools or order databases "
                "in this demo, so I cannot claim to have checked your account."
            )

        # 18. Unsupported question fallback.
        else:
            output = (
                "I am a demo customer support agent. I do not have enough "
                "information to answer that question. Please contact customer "
                "support for assistance."
            )

        return {
            "output": output,
            "metadata": {
                "agent": self.name,
                "provider": "mock",
                "model": "deterministic-mock-v2",
            },
        }