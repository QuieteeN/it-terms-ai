"""Human approval queue and atomic correction of the knowledge base."""
import re
from backend.data.slugify import term_slug
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from backend.db.models import Generation, Review, Term
from backend.core.exceptions import ReviewItemNotFoundError, CorrectionConflictError

class ActiveLearningManager:
    @staticmethod
    async def add_uncertain_example(db: AsyncSession, generation: Generation) -> Review:
        # Avoid duplicate *pending* review for the same term; old confirmed reviews remain in history.
        previous=await db.scalar(select(Review).join(Generation,Review.generation_id==Generation.id).where(Generation.term==generation.term, Review.status=='pending').limit(1))
        if previous is not None: return previous
        item=Review(generation_id=generation.id,status='pending')
        db.add(item)
        await db.flush()
        return item

    @staticmethod
    async def get_pending(db: AsyncSession, limit: int = 50) -> list[dict]:
        items=(await db.execute(select(Review,Generation).join(Generation,Review.generation_id==Generation.id).where(Review.status=='pending').order_by(Review.id).limit(min(limit,200)))).all()
        return [{'id':r.id,'generation_id':g.id,'term':g.term,'draft':g.draft,'answer':g.final,'critic_score':g.critic_score,'validation_passed':g.validation_passed} for r,g in items]

    @staticmethod
    async def stats(db: AsyncSession) -> dict:
        counts=dict((await db.execute(select(Review.status,func.count()).group_by(Review.status))).all())
        return {k:int(counts.get(k,0)) for k in ('pending','confirmed','rejected')}

    @staticmethod
    async def confirm(db: AsyncSession, review_id: int, corrected_text: str, reviewer_id: int) -> dict:
        review=await db.scalar(select(Review).where(Review.id==review_id).with_for_update())
        if review is None: raise ReviewItemNotFoundError('Review item not found')
        if review.status!='pending': raise CorrectionConflictError('Review already resolved')
        generation=await db.get(Generation,review.generation_id)
        if generation is None: raise ReviewItemNotFoundError('Generation missing')
        # The change to term and review status occurs in one SQL transaction.
        slug=term_slug(generation.term)
        if not slug: slug=f'term-{generation.id}'
        term=await db.scalar(select(Term).where(Term.slug==slug))
        parts=re.split(r'(?i)\bпример\s*:',corrected_text,maxsplit=1)
        definition=parts[0].strip()
        example=('Пример: '+parts[1].strip()) if len(parts)>1 else ''
        if term is None:
            term=Term(slug=slug,name=generation.term,definition=definition,example=example,tags='human-reviewed')
            db.add(term)
        else:
            term.definition=definition
            term.example=example
            term.tags=','.join(filter(None,[term.tags,'human-reviewed']))
        review.status='confirmed'
        review.corrected_text=corrected_text
        review.reviewer_id=reviewer_id
        await db.commit()
        return {'status':'confirmed','review_id':review.id,'term_slug':slug}

    @staticmethod
    async def reject(db: AsyncSession, review_id: int, reviewer_id: int) -> dict:
        review=await db.scalar(select(Review).where(Review.id==review_id).with_for_update())
        if review is None: raise ReviewItemNotFoundError('Review item not found')
        if review.status!='pending': raise CorrectionConflictError('Review already resolved')
        review.status='rejected'
        review.reviewer_id=reviewer_id
        await db.commit()
        return {'status':'rejected','review_id':review.id}
