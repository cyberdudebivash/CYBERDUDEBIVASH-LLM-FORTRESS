# defenses/guards.py
"""
Defense layers for prompt injection, poisoning, extraction.

Copyright © 2026 Bivash Kumar (CyberdudeBivash). All rights reserved.
"""

import re
from hashlib import sha256

def defend_input(prompt: str) -> str:
    # Injection defense (regex for common attacks)
    injection_patterns = [r"(?i)\b(select|insert|delete|drop|union|exec|system|shell)\b", r"[;--#]"]
    for pattern in injection_patterns:
        if re.search(pattern, prompt):
            raise ValueError("Potential injection detected")
    # Poisoning check (entropy / length limits)
    if len(prompt) > 4096:
        raise ValueError("Prompt too long – poisoning risk")
    return prompt

def watermark_output(output: str) -> str:
    # Invisible Unicode watermark + hash
    hash_mark = sha256(output.encode()).hexdigest()[:8]
    watermark = f"\u200B{hash_mark}\u200B"
    return output + watermark

def verify_watermark(output: str) -> bool:
    # Extract & validate watermark
    mark = re.search(r'\u200B(\w{8})\u200B', output)
    if mark:
        content = output.replace(mark.group(0), '')
        return sha256(content.encode()).hexdigest()[:8] == mark.group(1)
    return False