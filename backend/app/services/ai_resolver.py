from typing import Tuple

from ..models.ticket import Ticket


async def attempt_ai_resolution(ticket: Ticket) -> Tuple[bool, str | None]:
	# Stub: simple heuristic for demo
	title_lower = (ticket.title or "").lower()
	if "password" in title_lower:
		return True, "Reset password automatically via SSO API"
	if "vpn" in title_lower:
		return True, "Reapplied VPN profile and cleared DNS cache"
	return False, None

