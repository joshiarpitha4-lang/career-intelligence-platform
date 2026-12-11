"""Sentence-BERT skill embeddings: synonym check + optional fine-tuning on synonym pairs."""
import itertools
import numpy as np
from sentence_transformers import SentenceTransformer, util
from .taxonomy import SKILLS

BASE = "all-MiniLM-L6-v2"


def synonym_pairs():
    """All (synonym, canonical) pairs from the taxonomy."""
    return [(s, c.lower()) for c, syns in SKILLS.items() for s in syns if s != c.lower()]


def evaluate(model, threshold=0.85):
    pairs = synonym_pairs()
    a = model.encode([p[0] for p in pairs], convert_to_tensor=True)
    b = model.encode([p[1] for p in pairs], convert_to_tensor=True)
    sims = util.cos_sim(a, b).diagonal().cpu().numpy()
    print(f"mean cosine {sims.mean():.3f} | pairs >= {threshold}: {(sims >= threshold).mean():.1%} (target >= 85%)")
    return sims


def fine_tune(out_dir="reports/skill_sbert", epochs=3):
    """Pull synonyms together (swap in real job-description sentences when you have them)."""
    from sentence_transformers import InputExample, losses
    from torch.utils.data import DataLoader
    model = SentenceTransformer(BASE)
    ex = [InputExample(texts=[a, b]) for a, b in synonym_pairs()]
    loader = DataLoader(ex, shuffle=True, batch_size=16)
    model.fit(train_objectives=[(loader, losses.MultipleNegativesRankingLoss(model))], epochs=epochs, warmup_steps=5)
    model.save(out_dir)
    return model


def embed_skills(model, skills):
    """Mean embedding of a skill list (use as extra features)."""
    return np.mean(model.encode(list(skills)), axis=0) if skills else np.zeros(model.get_sentence_embedding_dimension())


if __name__ == "__main__":
    print("Before fine-tuning:"); evaluate(SentenceTransformer(BASE))
    print("After fine-tuning:"); evaluate(fine_tune())
