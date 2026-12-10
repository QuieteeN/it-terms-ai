from sqlalchemy.ext.asyncio import AsyncSession
from backend.hitl.active_learning import ActiveLearningManager

class FeedbackHandler:
    @staticmethod
    async def save_correction(db: AsyncSession, review_id: int, corrected_text: str, reviewer_id: int) -> dict:
        return await ActiveLearningManager.confirm(db,review_id,corrected_text,reviewer_id)
