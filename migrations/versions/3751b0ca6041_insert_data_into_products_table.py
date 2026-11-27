"""Insert data into products table

Revision ID: 3751b0ca6041
Revises: 9c65e755b9d0
Create Date: 2026-11-27 04:41:54.680784

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.sql import column, table


# revision identifiers, used by Alembic.
revision = '3751b0ca6041'
down_revision = '9c65e755b9d0'
branch_labels = None
depends_on = None


def upgrade():
    categories_table = table(
        'categories',
        column('id', sa.Integer),
        column('name', sa.String),
    )

    products_table = table(
        'products',
        column('name', sa.String),
        column('price', sa.Float),
        column('active', sa.Boolean),
        column('category_id', sa.Integer),
    )

    op.bulk_insert(
        categories_table,
        [
            {'id': 2, 'name': 'Electronics'},
            {'id': 3, 'name': 'Books'},
            {'id': 4, 'name': 'Clothing'},
        ],
    )

    op.bulk_insert(
        products_table,
        [
            {'name': 'Laptop', 'price': 1200.0, 'active': True, 'category_id': 2},
            {'name': 'Smartphone', 'price': 800.0, 'active': True, 'category_id': 2},
            {'name': 'Novel', 'price': 20.0, 'active': True, 'category_id': 3},
            {'name': 'T-Shirt', 'price': 25.0, 'active': False, 'category_id': 4},
        ],
    )


def downgrade():
    op.execute(
        """
        DELETE FROM products
        WHERE name IN ('Laptop', 'Smartphone', 'Novel', 'T-Shirt');
        """
    )

    op.execute(
        """
        DELETE FROM categories
        WHERE name IN ('Electronics', 'Books', 'Clothing');
        """
    )
