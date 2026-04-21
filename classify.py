import pandas as pd
from pathlib import Path

RAW = Path(r"C:\Users\swapn\Desktop\returns-forensics-engine\00_data\raw")
OUT = Path(r"C:\Users\swapn\Desktop\returns-forensics-engine\00_data\processed")
OUT.mkdir(exist_ok=True)

print("Loading data...")
reviews = pd.read_csv(RAW / "olist_order_reviews_dataset.csv")
orders = pd.read_csv(RAW / "olist_orders_dataset.csv")

# Merge
df = reviews.merge(orders[['order_id','order_status','order_purchase_timestamp']], 
                   on='order_id', how='left')

# Clean comment
df['comment'] = df['review_comment_message'].fillna('').str.strip().str.lower()
df['comment_len'] = df['comment'].str.len()

# Return proxy
df['rs1'] = df['order_status'] == 'canceled'
df['rs2'] = (df['review_score'] <= 2) & (df['comment_len'] >= 15)
return_kw = r'devolv|trocar|cancelar|reembolso|estorn|nao quero|não quero'
df['rs3'] = (df['review_score'] <= 3) & df['comment'].str.contains(return_kw, na=False)
df['is_return_signal'] = df['rs1'] | df['rs2'] | df['rs3']

# Time cohort
df['order_purchase_timestamp'] = pd.to_datetime(df['order_purchase_timestamp'], errors='coerce')
df['time_cohort'] = df['order_purchase_timestamp'].dt.to_period('Q').astype(str)

print("Classifying...")

# Score functions
def score_defect(t):
    s = 0
    if 'veio com defeito' in t: s += 5
    if 'chegou com defeito' in t: s += 5
    if 'produto defeituoso' in t: s += 5
    if 'parou de funcionar' in t: s += 4
    if 'com defeito' in t: s += 4
    if 'defeito' in t: s += 3
    if 'nao funciona' in t: s += 3
    if 'não funciona' in t: s += 3
    if 'nao liga' in t: s += 3
    if 'não liga' in t: s += 3
    if 'nao carrega' in t: s += 3
    if 'não carrega' in t: s += 3
    if 'defeituoso' in t: s += 3
    if 'parou de func' in t: s += 4
    if 'nao bate' in t: s += 3
    if 'não bate' in t: s += 3
    if 'furacoes nao' in t: s += 3
    if 'furações não' in t: s += 3
    if 'nao fecha' in t: s += 3
    if 'não fecha' in t: s += 3
    if 'nao encaixa' in t: s += 2
    if 'não encaixa' in t: s += 2
    if 'nao exerce' in t: s += 4
    if 'não exerce' in t: s += 4
    if 'nao exerce sua funcao' in t: s += 5
    if 'não exerce sua função' in t: s += 5
    if 'liga mas nao' in t: s += 4
    if 'liga mas não' in t: s += 4
    if 'nao carrega mp3' in t: s += 5
    if 'não carrega mp3' in t: s += 5
    if 'tinta espalhou' in t: s += 4
    if 'impressao sai falhada' in t: s += 4
    if 'impressão sai falhada' in t: s += 4
    if 'deu defeito' in t: s += 4
    if 'com defeito na' in t: s += 4
    return s

def score_transit(t):
    s = 0
    if 'chegou quebrado' in t: s += 5
    if 'tampa quebrada' in t: s += 5
    if 'tabua quebrada' in t: s += 5
    if 'tábua quebrada' in t: s += 5
    if 'pedacinho quebrado' in t: s += 4
    if 'veio solto em caixa' in t: s += 3
    if 'cinto veio solto' in t: s += 3
    if 'amassado' in t and 'carteira' in t: s += 4
    if 'veio quebrado' in t: s += 5
    if 'veio danificado' in t: s += 5
    if 'embalagem danificada' in t: s += 5
    if 'avariado' in t: s += 4
    if 'caixa amassada' in t: s += 4
    if 'caixa destruida' in t: s += 4
    if 'danificad' in t: s += 3
    if 'amassad' in t: s += 3
    if 'trincado' in t: s += 3
    if 'mal embalado' in t: s += 3
    if 'quebrado' in t: s += 2
    if 'riscado' in t: s += 2
    if 'produto quebrado' in t: s += 4
    if 'chegou danificado' in t: s += 5
    if 'arranhado' in t: s += 3
    if 'muito arranhado' in t: s += 4
    if 'riscado' in t: s += 3
    if 'tampa veio quebrada' in t: s += 5
    if 'veio com uma parte' in t: s += 3
    if 'embalagem chegou' in t and 'amassada' in t: s += 5
    if 'caixa veio' in t and 'amassada' in t: s += 5
    if 'produto danificado' in t: s += 4
    if 'recebi o produto danificado' in t: s += 5
    if 'moldura quebrada' in t: s += 5
    if 'pequenos furos' in t: s += 3
    if 'veio com furos' in t: s += 4
    if 'caixa danificada' in t: s += 4
    if 'embalagem aberta' in t: s += 3
    if 'embalagem estava aberta' in t: s += 4
    if 'toda amassada' in t: s += 4
    if 'todo amassado' in t: s += 4
    if 'tela quebrada' in t: s += 5
    if 'vidro quebrado' in t: s += 5
    if 'toda quebrada' in t: s += 5
    if 'todo quebrado' in t: s += 5
    if 'totalmente quebrado' in t: s += 5
    if 'chegou quebrada' in t: s += 5
    if 'veio quebrada' in t: s += 5
    if 'veio com a tela' in t: s += 4
    if 'ponta quebrada' in t: s += 4
    if 'pedaco quebrado' in t: s += 4
    if 'pedaço quebrado' in t: s += 4
    if 'caixa chegou' in t and 'amassada' in t: s += 5
    if 'sem segurança' in t and 'embalagem' in t: s += 4
    if 'saco plastico' in t: s += 3
    if 'saco plástico' in t: s += 3
    return s

def score_wrongitem(t):
    s = 0
    if 'produto errado' in t: s += 5
    if 'dupla face' in t and 'uma face' in t: s += 5
    if 'totalmente diferente do solicitado' in t: s += 5
    if 'diferente do solicitado' in t: s += 5
    if 'nao quero este produto' in t: s += 3
    if 'não quero este produto' in t: s += 3
    if 'veio 1 de bebe' in t: s += 5
    if 'veio de bebe' in t and 'pedi' in t: s += 5
    if 'cobres leitos' in t and 'errados' in t: s += 5
    if 'cor e padrao' in t and 'errado' in t: s += 4
    if 'cor e padrão' in t and 'errado' in t: s += 4
    if 'acoplador' in t and 'diferente' in t: s += 4
    if 'veio manopla' in t: s += 4
    if 'nao condiz' in t: s += 4
    if 'não condiz' in t: s += 4
    if 'nao condiz com o produto' in t: s += 5
    if 'não condiz com o produto' in t: s += 5
    if 'veio duplicado' in t: s += 4
    if 'pontas amassadas' in t: s += 3
    if 'outro faltando' in t: s += 4
    if 'veio errado' in t: s += 5
    if 'enviaram errado' in t: s += 5
    if 'mandaram errado' in t: s += 5
    if 'entregaram errado' in t: s += 5
    if 'recebi errado' in t: s += 5
    if 'diferente do que comprei' in t: s += 5
    if 'diferente do pedido' in t: s += 5
    if 'modelo errado' in t: s += 5
    if 'item errado' in t: s += 5
    if 'nao era o que pedi' in t: s += 5
    if 'não era o que pedi' in t: s += 5
    if 'nao foi o que comprei' in t: s += 5
    if 'não foi o que comprei' in t: s += 5
    if 'produto correto' in t and 'nao' in t: s += 4
    if 'produto correto' in t and 'não' in t: s += 4
    if 'cor errada' in t: s += 4
    if 'tamanho errado' in t: s += 4
    if 'nao era o que' in t: s += 4
    if 'não era o que' in t: s += 4
    if 'outra marca' in t: s += 4
    if 'marca errada' in t: s += 4
    if 'veio diferente' in t: s += 3
    if 'produto diferente' in t: s += 3
    if 'totalmente diferente do que' in t: s += 5
    if 'diferente do que eu comprei' in t: s += 5
    if 'nao e o que pedi' in t: s += 5
    if 'não é o que pedi' in t: s += 5
    if 'so recebi' in t: s += 3
    if 'só recebi' in t: s += 3
    if 'recebi somente' in t: s += 3
    if 'recebi apenas' in t: s += 3
    if 'faltando' in t: s += 2
    if 'faltou' in t: s += 2
    if 'falta um' in t: s += 3
    if 'falta uma' in t: s += 3
    if 'veio so' in t: s += 3
    if 'veio só' in t: s += 3
    if 'comprei 2' in t and 'recebi 1' in t: s += 4
    if 'comprei dois' in t and 'recebi um' in t: s += 4
    if 'comprei 3' in t and 'recebi 2' in t: s += 4
    if 'comprei 4' in t and 'recebi 1' in t: s += 4
    if 'comprei 3' in t and 'recebi' in t: s += 4
    if 'comprei tres' in t and 'recebi' in t: s += 4
    if 'comprei quatro' in t and 'recebi' in t: s += 4
    if 'comprei 4' in t and 'recebi' in t: s += 4
    if 'equivalente' in t: s += 3
    if 'cor era' in t and 'recebi' in t: s += 4
    if 'pedido, a cor' in t: s += 4
    if 'so falta receber' in t: s += 4
    if 'só falta receber' in t: s += 4
    if 'falta receber' in t: s += 3
    if 'entrega veio incompleta' in t: s += 5
    if 'veio incompleta' in t: s += 4
    if 'so veio' in t: s += 3
    if 'só veio' in t: s += 3
    if 'encaminhou uma' in t: s += 3
    if 'recebi uma' in t and 'comprei' in t: s += 3
    if 'nao recebi a capa' in t: s += 4
    if 'não recebi a capa' in t: s += 4
    if 'nao e o modelo' in t: s += 5
    if 'não é o modelo' in t: s += 5
    if 'nao e o mesmo modelo' in t: s += 5
    if 'falta o segundo' in t: s += 4
    if 'falta o outro' in t: s += 4
    if 'segundo produto' in t: s += 3
    if 'nao recebi o segundo' in t: s += 4
    if 'não recebi o segundo' in t: s += 4
    return s

def score_mismatch(t):
    s = 0
    if 'diferente da foto' in t: s += 5
    if 'diferente do anuncio' in t: s += 5
    if 'diferente do anúncio' in t: s += 5
    if 'propaganda enganosa' in t: s += 5
    if 'nao era o que esperava' in t: s += 4
    if 'não era o que esperava' in t: s += 4
    if 'nao corresponde' in t: s += 4
    if 'não corresponde' in t: s += 4
    if 'enganoso' in t: s += 4
    if 'me senti enganado' in t: s += 5
    if 'senti enganada' in t: s += 5
    if 'qualidade inferior' in t: s += 3
    if 'qualidade ruim' in t: s += 3
    if 'qualidade muito ruim' in t: s += 4
    if 'pessima qualidade' in t: s += 3
    if 'péssima qualidade' in t: s += 3
    if 'qualidade deixa' in t: s += 3
    if 'deixa a desejar' in t: s += 3
    if 'menor do que' in t: s += 3
    if 'nao e o que' in t: s += 3
    if 'não é o que' in t: s += 3
    if 'nao ficou como' in t: s += 3
    if 'nao e exatamente' in t: s += 4
    if 'não é exatamente' in t: s += 4
    if 'nao e o que esperava' in t: s += 4
    if 'não é o que esperava' in t: s += 4
    if 'totalmente diferente' in t: s += 4
    if 'muito diferente' in t: s += 4
    if 'material fraco' in t: s += 3
    if 'material ruim' in t: s += 3
    if 'material de pessima' in t: s += 4
    if 'material de péssima' in t: s += 4
    if 'nao gostei' in t and 'qualidade' in t: s += 3
    if 'não gostei' in t and 'qualidade' in t: s += 3
    if 'nao encaixa' in t: s += 3
    if 'não encaixa' in t: s += 3
    if 'produto feio' in t: s += 2
    if 'muito pequeno' in t: s += 3
    if 'muito fraco' in t: s += 3
    if 'nao e da melhor qualidade' in t: s += 3
    if 'não é da melhor qualidade' in t: s += 3
    if 'nao e a melhor qualidade' in t: s += 3
    if 'anuncio diz' in t: s += 4
    if 'anúncio diz' in t: s += 4
    if 'nao veio nenhum' in t: s += 3
    if 'não veio nenhum' in t: s += 3
    if 'so ilustrativo' in t: s += 4
    if 'só ilustrativo' in t: s += 4
    if 'nao e verdade' in t: s += 4
    if 'não é verdade' in t: s += 4
    if 'papel sem protecao' in t: s += 3
    if 'papel sem proteção' in t: s += 3
    if 'nao ficou bonito' in t: s += 2
    if 'nao tem qualidade' in t: s += 3
    if 'não tem qualidade' in t: s += 3
    if 'muito dobrado' in t: s += 3
    return s

def score_remorse(t):
    s = 0
    if 'me arrepend' in t: s += 5
    if 'arrependid' in t: s += 5
    if 'comprei errado' in t: s += 5
    if 'nao quero o produto' in t: s += 5
    if 'não quero o produto' in t: s += 5
    if 'mudei de ideia' in t: s += 5
    if 'encontrei mais barato' in t: s += 5
    if 'achei mais barato' in t: s += 5
    if 'nao quero mais' in t: s += 4
    if 'não quero mais' in t: s += 4
    if 'nao preciso mais' in t: s += 4
    if 'não preciso mais' in t: s += 4
    if 'desisti' in t: s += 3
    if 'quero cancelar' in t: s += 3
    if 'quero devolver' in t: s += 2
    if 'nao quero nao' in t: s += 4
    if 'não quero não' in t: s += 4
    # Removed 'cancelei' — too broad
    return s

def assign_class(row):
    t = row['comment']
    sd = score_defect(t)
    st = score_transit(t)
    sw = score_wrongitem(t)
    sm = score_mismatch(t)
    sr = score_remorse(t)
    
    # Dampen transit score if customer explicitly says product is fine
    if 'produto em si esta' in t or 'produto em si está' in t:
        st = max(0, st - 5)
    if 'nao ocasionou dano' in t or 'não ocasionou dano' in t:
        st = max(0, st - 10)
    if 'produto esta otimo' in t or 'produto está ótimo' in t:
        st = max(0, st - 5)

    # Dampen remorse score for positive context regret
    if 'arrependi' in t and ('maravilhosa' in t or 'perfeita' in t or 'otimo' in t or 'ótimo' in t or 'antes' in t):
        sr = 0
    if 'desistiram da venda' in t:
        sr = 0
    if 'desisti da compra' in t and 'cancelada' not in t and 'nao quero' not in t and 'não quero' not in t:
        sr = max(0, sr - 3)
    if 'arrependo por nao ter comprado antes' in t:
        sr = 0
    if 'arrependo de nao ter comprado' in t:
        sr = 0
    if 'nao quero mais receber emails' in t:
        sr = 0
    if 'nao quero mais receber' in t and 'produto' not in t:
        sr = 0
    if 'desisti da compra' in t and 'correios' in t:
        sr = 0
    if 'parado nos correios' in t:
        sr = 0
    
    max_s = max(sd, st, sw, sm, sr)
    
    # High confidence override
    if max_s >= 4:
        if sw == max_s: return 'WRONG_ITEM'
        if st == max_s: return 'TRANSIT_DAMAGE'
        if sd == max_s: return 'PRODUCT_DEFECT'
        if sm == max_s: return 'SPEC_MISMATCH'
        if sr == max_s: return 'BUYER_REMORSE'
    
    # Standard path
    if not row['is_return_signal']:
        return 'NO_RETURN_SIGNAL'
    if max_s == 0:
        return 'NO_RETURN_SIGNAL'
    if sw == max_s: return 'WRONG_ITEM'
    if st == max_s: return 'TRANSIT_DAMAGE'
    if sd == max_s: return 'PRODUCT_DEFECT'
    if sm == max_s: return 'SPEC_MISMATCH'
    if sr == max_s: return 'BUYER_REMORSE'
    return 'NO_RETURN_SIGNAL'

# Apply scores
df['score_defect'] = df['comment'].apply(score_defect)
df['score_transit'] = df['comment'].apply(score_transit)
df['score_wrongitem'] = df['comment'].apply(score_wrongitem)
df['score_mismatch'] = df['comment'].apply(score_mismatch)
df['score_remorse'] = df['comment'].apply(score_remorse)
df['max_score'] = df[['score_defect','score_transit','score_wrongitem',
                       'score_mismatch','score_remorse']].max(axis=1)
df['assigned_class'] = df.apply(assign_class, axis=1)

print("\n=== CLASS DISTRIBUTION ===")
print(df['assigned_class'].value_counts())

print("\n=== RETURN SIGNAL COUNT ===")
print(f"Total return signals: {df['is_return_signal'].sum():,}")
print(f"Classified (non-zero score): {(df['max_score']>0).sum():,}")

print("\n=== SAMPLE CLASSIFIED RECORDS ===")
sample = df[df['max_score']>0][['review_id','comment','assigned_class',
                                  'score_defect','score_transit',
                                  'score_wrongitem','max_score']].head(20)
print(sample.to_string())

# Save
out_cols = ['review_id','order_id','review_score','comment','comment_len',
            'order_status','order_purchase_timestamp','time_cohort',
            'is_return_signal','rs1','rs2','rs3',
            'score_defect','score_transit','score_wrongitem',
            'score_mismatch','score_remorse','max_score','assigned_class']
df[out_cols].to_csv(OUT / "classified_returns.csv", index=False)
print(f"\nSaved to 00_data/processed/classified_returns.csv")
print(f"Total records: {len(df):,}")