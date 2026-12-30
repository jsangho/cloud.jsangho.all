from fastapi import APIRouter

from kayfabe.adapter.inbound.api.v1.ai_lab_router import ai_lab_router
from kayfabe.adapter.inbound.api.v1.ai_prediction_router import ai_prediction_router
from kayfabe.adapter.inbound.api.v1.career_sandbox_router import career_sandbox_router
from kayfabe.adapter.inbound.api.v1.data_center_router import data_center_router
from kayfabe.adapter.inbound.api.v1.event_status_router import event_status_router
from kayfabe.adapter.inbound.api.v1.event_wiki_profile_router import (
    event_wiki_profile_router,
)
from kayfabe.adapter.inbound.api.v1.headlines_router import headlines_router
from kayfabe.adapter.inbound.api.v1.match_press_router import match_press_router
from kayfabe.adapter.inbound.api.v1.ple_career_record_router import (
    ple_career_record_router,
)
from kayfabe.adapter.inbound.api.v1.ple_events_router import ple_events_router
from kayfabe.adapter.inbound.api.v1.ple_match_pick_router import ple_match_pick_router
from kayfabe.adapter.inbound.api.v1.ple_matches_router import ple_matches_router
from kayfabe.adapter.inbound.api.v1.result_verification_router import (
    result_verification_router,
)
from kayfabe.adapter.inbound.api.v1.sandbox_router import sandbox_router
from kayfabe.adapter.inbound.api.v1.shop_router import shop_router
from kayfabe.adapter.inbound.api.v1.title_acquisitions_router import (
    title_acquisitions_router,
)
from kayfabe.adapter.inbound.api.v1.title_reigns_router import title_reigns_router
from kayfabe.adapter.inbound.api.v1.wiki_pageviews_router import wiki_pageviews_router
from kayfabe.adapter.inbound.api.v1.wrestler_chat_router import wrestler_chat_router
from kayfabe.adapter.inbound.api.v1.wrestler_wiki_profile_router import (
    wrestler_wiki_profile_router,
)

kayfabe_router = APIRouter(tags=["kayfabe"])
kayfabe_router.include_router(ple_events_router)
kayfabe_router.include_router(event_status_router)
kayfabe_router.include_router(result_verification_router)
kayfabe_router.include_router(data_center_router)
kayfabe_router.include_router(title_reigns_router)
kayfabe_router.include_router(wiki_pageviews_router)
kayfabe_router.include_router(wrestler_wiki_profile_router)
kayfabe_router.include_router(ple_career_record_router)
kayfabe_router.include_router(event_wiki_profile_router)
kayfabe_router.include_router(headlines_router)
kayfabe_router.include_router(match_press_router)
kayfabe_router.include_router(sandbox_router)
kayfabe_router.include_router(career_sandbox_router)
kayfabe_router.include_router(ai_lab_router)
kayfabe_router.include_router(ai_prediction_router)
kayfabe_router.include_router(ple_match_pick_router)
kayfabe_router.include_router(ple_matches_router)
kayfabe_router.include_router(shop_router)
kayfabe_router.include_router(title_acquisitions_router)
kayfabe_router.include_router(wrestler_chat_router)

__all__ = ["kayfabe_router"]
