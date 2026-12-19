# Databases

## SQL versus NoSQL
Relational databases such as MySQL store data in tables with a fixed schema and support joins and transactions. Document databases such as MongoDB store flexible JSON-like documents and scale out horizontally with ease.

## Indexes
An index is a data structure, usually a B-tree, that speeds up reads on a column at the cost of slower writes and extra storage. Index columns used often in WHERE clauses and joins.

## Normalization
Normalization organises tables to reduce redundancy. Third normal form removes columns that depend on non-key columns. Denormalise deliberately when read performance matters more.

## ACID Transactions
ACID stands for atomicity, consistency, isolation and durability. A transaction either commits completely or rolls back, so a bank transfer never debits one account without crediting the other.
