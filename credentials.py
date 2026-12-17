"""
YadaCoin Open Source License (YOSL) v1.1

Copyright (c) 2017-2026 Matthew Vogel, Reynold Vogel, Inc.

This software is licensed under YOSL v1.1 – for personal and research use only.
NO commercial use, NO blockchain forks, and NO branding use without permission.

For commercial license inquiries, contact: info@yadacoin.io

Full license terms: see LICENSE.txt in this repository.
"""

"""
Compatibility re-export. The verifier lives in ``yadacoin.verifier.credential_verifier``.
"""

from yadacoin.verifier.credential_verifier import (  # noqa: F401
    ADULT_CLAIMS,
    PresentationError,
    badge_satisfies,
    badges_include_over18,
    canonical_issuer,
    claim_matches,
    credential_requirement,
    credential_requirements,
    credentials_satisfy,
    is_adult_post,
    issuer_id,
    issuer_matches,
    looks_like_username,
    presentation_from_parts,
    requirement_applies,
    same_issuer,
    verify_presentation,
)
