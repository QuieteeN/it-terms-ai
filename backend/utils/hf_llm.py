"""Optional local HF model, loaded only when selected (memory intensive)."""
from functools import lru_cache
from backend.core.config import get_settings

@lru_cache(maxsize=1)
def get_hf_llm():
    from transformers import AutoTokenizer, AutoModelForCausalLM
    settings=get_settings()
    tokenizer=AutoTokenizer.from_pretrained(settings.HF_MODEL,token=settings.HF_TOKEN or None)
    model=AutoModelForCausalLM.from_pretrained(settings.HF_MODEL,token=settings.HF_TOKEN or None).to('cpu')
    model.eval()
    return model,tokenizer

def unload_hf_llm():
    get_hf_llm.cache_clear()

def generate_hf(prompt: str) -> str:
    import torch
    model,tokenizer=get_hf_llm()
    text=tokenizer.apply_chat_template([{'role':'user','content':prompt}],tokenize=False,add_generation_prompt=True)
    inputs=tokenizer(text,return_tensors='pt')
    with torch.inference_mode():
        out=model.generate(**inputs,max_new_tokens=256,do_sample=False,pad_token_id=tokenizer.eos_token_id)
    return tokenizer.decode(out[0][inputs['input_ids'].shape[1]:],skip_special_tokens=True).strip()
