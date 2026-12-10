from backend.retrieval.hybrid_retriever import reciprocal_rank_fusion
from backend.retrieval.bm25_index import BM25Index

def test_rrf_deduplicates_and_adds_scores():
    a={'slug':'docker','name':'Docker'}
    b={'slug':'git','name':'Git'}
    result=reciprocal_rank_fusion([[a,b],[a]],limit=2)
    assert len(result)==2 and result[0]['slug']=='docker'
    assert result[0]['rrf_score']>result[1]['rrf_score']

def test_lexical_search_term_exact():
    index=BM25Index([{'slug':'docker','name':'Docker','definition':'Контейнеры и образы'}, {'slug':'sql','name':'SQL','definition':'Запросы и базы данных'}])
    assert index.search('Docker')[0]['slug']=='docker'

def test_uuid5_is_stable():
    import uuid
    assert uuid.uuid5(uuid.NAMESPACE_URL, 'it-terms-ai:docker')==uuid.uuid5(uuid.NAMESPACE_URL, 'it-terms-ai:docker')
