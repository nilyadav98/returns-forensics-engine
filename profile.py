import pandas as pd
from pathlib import Path

RAW = Path("00_data/raw")

# Load tables
orders = pd.read_csv(RAW / "olist_orders_dataset.csv", parse_dates=[
    'order_purchase_timestamp','order_approved_at',
    'order_delivered_carrier_date','order_delivered_customer_date',
    'order_estimated_delivery_date'])
reviews = pd.read_csv(RAW / "olist_order_reviews_dataset.csv", parse_dates=[
    'review_creation_date','review_answer_timestamp'])
items = pd.read_csv(RAW / "olist_order_items_dataset.csv")
products = pd.read_csv(RAW / "olist_products_dataset.csv")
customers = pd.read_csv(RAW / "olist_customers_dataset.csv")
sellers = pd.read_csv(RAW / "olist_sellers_dataset.csv")
payments = pd.read_csv(RAW / "olist_order_payments_dataset.csv")
trans = pd.read_csv(RAW / "product_category_name_translation.csv")

print("=== ROW COUNTS ===")
for name, df in [('orders',orders),('reviews',reviews),('items',items),
                 ('products',products),('customers',customers),
                 ('sellers',sellers),('payments',payments)]:
    print(f"{name:12s} {len(df):>8,}")

print("\n=== DATE RANGE ===")
print(f"orders:  {orders['order_purchase_timestamp'].min()} to {orders['order_purchase_timestamp'].max()}")
print(f"reviews: {reviews['review_creation_date'].min()} to {reviews['review_creation_date'].max()}")

print("\n=== ORDER STATUS MIX ===")
print(orders['order_status'].value_counts(normalize=True).mul(100).round(2))

print("\n=== REVIEW SCORE DISTRIBUTION ===")
print(reviews['review_score'].value_counts().sort_index())
print(f"pct 1-2 star: {(reviews['review_score']<=2).mean()*100:.2f}%")

print("\n=== COMMENT POPULATION ===")
reviews['has_comment'] = reviews['review_comment_message'].notna() & \
    (reviews['review_comment_message'].str.strip().str.len() > 0)
print(f"has non-empty comment: {reviews['has_comment'].mean()*100:.2f}%")
reviews['comment_len'] = reviews['review_comment_message'].fillna('').str.len()
print("\ncomment length stats (non-empty only):")
print(reviews.loc[reviews['has_comment'],'comment_len'].describe().round(1))

print("\n=== RETURN PROXY COUNTS ===")
rv = reviews.merge(orders[['order_id','order_status']], on='order_id', how='left')
rv['comment'] = rv['review_comment_message'].fillna('').str.lower()
return_kw = r'(devolv|trocar|cancelar|reembolso|estorn|quero meu dinheiro|nao quero|não quero)'
rv['kw_hit'] = rv['comment'].str.contains(return_kw, regex=True, na=False)
rv['len_ok'] = rv['comment'].str.len() >= 15
rv['rs1'] = rv['order_status'] == 'canceled'
rv['rs2'] = (rv['review_score'] <= 2) & rv['len_ok']
rv['rs3'] = (rv['review_score'] <= 3) & rv['kw_hit']
rv['is_return_signal'] = rv[['rs1','rs2','rs3']].any(axis=1)
print(f"Rule 1 - canceled orders:      {rv['rs1'].sum():>6,}")
print(f"Rule 2 - low score + comment:  {rv['rs2'].sum():>6,}")
print(f"Rule 3 - low score + keyword:  {rv['rs3'].sum():>6,}")
print(f"TOTAL return signal (union):   {rv['is_return_signal'].sum():>6,}  ({rv['is_return_signal'].mean()*100:.2f}%)")

print("\n=== RETURN RATE BY QUARTER ===")
rvo = rv.merge(orders[['order_id','order_purchase_timestamp']], on='order_id', how='left')
rvo['cohort'] = rvo['order_purchase_timestamp'].dt.to_period('Q').astype(str)
cohort_tbl = rvo.groupby('cohort').agg(
    total=('is_return_signal','size'),
    returns=('is_return_signal','sum')
).assign(rate_pct=lambda x: (x['returns']/x['total']*100).round(2))
print(cohort_tbl)

print("\n=== TOP 15 PRODUCT CATEGORIES ===")
prod = products.merge(trans, on='product_category_name', how='left')
cat_items = items.merge(prod[['product_id','product_category_name_english']], on='product_id', how='left')
print(cat_items['product_category_name_english'].value_counts().head(15))

print("\n=== SELLERS & CUSTOMERS ===")
print(f"unique sellers:            {sellers['seller_id'].nunique():>6,}")
print(f"unique customers (person): {customers['customer_unique_id'].nunique():>6,}")
multi = customers.groupby('customer_unique_id').size()
print(f"customers with 2+ orders:  {(multi>1).sum():>6,}")