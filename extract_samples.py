import pandas as pd
import numpy as np
from pathlib import Path

RAW = Path("00_data/raw")
OUT = Path("02_labels/strata_samples")

# Load
reviews = pd.read_csv(RAW / "olist_order_reviews_dataset.csv")
orders = pd.read_csv(RAW / "olist_orders_dataset.csv")

# Merge to get order_status
rv = reviews.merge(orders[['order_id','order_status']], on='order_id', how='left')
rv['comment'] = rv['review_comment_message'].fillna('').str.strip()
rv['comment_len'] = rv['comment'].str.len()

# Keep only rows with non-empty comments (we need text to classify)
rv_text = rv[rv['comment_len'] >= 10].copy()

np.random.seed(42)

# --- STRATUM 1: 1-star reviews ---
s1 = rv_text[rv_text['review_score'] == 1].sample(50)
s1['stratum'] = 'S1_one_star'

# --- STRATUM 2: 2-star reviews ---
s2 = rv_text[rv_text['review_score'] == 2].sample(50)
s2['stratum'] = 'S2_two_star'

# --- STRATUM 3: damage/broken keywords ---
dmg_kw = r'(danificad|quebrad|amassad|avariado|destroçad|danificou|chegou quebrado|veio quebrado|veio danificado|embalagem danificada|caixa amassada)'
s3_pool = rv_text[rv_text['comment'].str.contains(dmg_kw, case=False, regex=True, na=False)]
s3 = s3_pool.sample(min(50, len(s3_pool)))
s3['stratum'] = 'S3_damage_keywords'

# --- STRATUM 4: remorse/mind-change keywords ---
remorse_kw = r'(me arrepend|não quero|nao quero|desisti|mudei de ideia|achei mais barato|encontrei mais barato|não preciso|nao preciso|comprei errado)'
s4_pool = rv_text[rv_text['comment'].str.contains(remorse_kw, case=False, regex=True, na=False)]
s4 = s4_pool.sample(min(50, len(s4_pool)))
s4['stratum'] = 'S4_remorse_keywords'

# --- STRATUM 5: wrong item / mismatch keywords ---
mismatch_kw = r'(produto errado|veio errado|cor errada|tamanho errado|modelo errado|não era o que|nao era o que|diferente do anuncio|diferente da foto|diferente do que|veio diferente)'
s5_pool = rv_text[rv_text['comment'].str.contains(mismatch_kw, case=False, regex=True, na=False)]
s5 = s5_pool.sample(min(50, len(s5_pool)))
s5['stratum'] = 'S5_mismatch_keywords'

# --- STRATUM 6: random baseline ---
# Exclude reviews already in other strata
used_ids = set(s1['review_id']) | set(s2['review_id']) | set(s3['review_id']) | set(s4['review_id']) | set(s5['review_id'])
s6_pool = rv_text[~rv_text['review_id'].isin(used_ids)]
s6 = s6_pool.sample(50)
s6['stratum'] = 'S6_random_baseline'

# --- Save each stratum ---
cols = ['review_id','order_id','review_score','comment','stratum']

for stratum, df in [('S1_one_star', s1),
                     ('S2_two_star', s2),
                     ('S3_damage_keywords', s3),
                     ('S4_remorse_keywords', s4),
                     ('S5_mismatch_keywords', s5),
                     ('S6_random_baseline', s6)]:
    df[cols].to_csv(OUT / f"{stratum}.csv", index=False)
    print(f"Saved {stratum}: {len(df)} rows")

# --- Also save combined file ---
combined = pd.concat([s1, s2, s3, s4, s5, s6])[cols]
combined = combined.reset_index(drop=True)
combined.to_csv(Path("02_labels") / "all_samples_unlabeled.csv", index=False)
print(f"\nCombined file saved: {len(combined)} rows")
print("\nStratum breakdown:")
print(combined['stratum'].value_counts())