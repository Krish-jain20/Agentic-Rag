-- All times are local Brazilian times. Money is in reais (R$).

CREATE TABLE customers (
  customer_id text PRIMARY KEY,       -- new for every order. Join key to orders
  customer_unique_id text NOT NULL,   -- the person. Use it to count people or repeat buyers
  city text NOT NULL,                 -- lower case, without accents, for example 'sao paulo'
  state char(2) NOT NULL              -- for example 'SP', 'RJ', 'MG'
);

CREATE TABLE orders (                 -- one row for each order
  order_id text PRIMARY KEY,
  customer_id text NOT NULL REFERENCES customers,
  status text NOT NULL,               -- approved, canceled, created, delivered, invoiced, processing, shipped, unavailable
  purchased_at timestamp NOT NULL,
  approved_at timestamp,
  handed_to_carrier_at timestamp,
  delivered_at timestamp,             -- when the customer got it. NULL for some delivered orders
  estimated_delivery_at timestamp NOT NULL  -- the date shown at purchase
);

CREATE TABLE products (
  product_id text PRIMARY KEY,
  category text,                      -- English, for example 'health_beauty', 'bed_bath_table'. NULL when unknown
  weight_g integer
);

CREATE TABLE sellers (
  seller_id text PRIMARY KEY,
  city text NOT NULL,
  state char(2) NOT NULL
);

CREATE TABLE order_items (            -- one row for each piece in an order
  order_id text NOT NULL REFERENCES orders,
  item_number integer NOT NULL,
  product_id text NOT NULL REFERENCES products,
  seller_id text NOT NULL REFERENCES sellers,
  price numeric(10,2) NOT NULL,       -- without freight
  freight numeric(10,2) NOT NULL,
  PRIMARY KEY (order_id, item_number)
);

CREATE TABLE payments (               -- an order can have several payments
  order_id text NOT NULL REFERENCES orders,
  payment_number integer NOT NULL,
  type text NOT NULL,                 -- boleto, credit_card, debit_card, not_defined, voucher
  installments integer NOT NULL,
  value numeric(10,2) NOT NULL,
  PRIMARY KEY (order_id, payment_number)
);

CREATE TABLE reviews (                -- an order can have several reviews, and a review several orders
  review_id text NOT NULL,
  order_id text NOT NULL REFERENCES orders,
  score integer NOT NULL,             -- 1 to 5
  created_at timestamp NOT NULL,
  PRIMARY KEY (review_id, order_id)
);
