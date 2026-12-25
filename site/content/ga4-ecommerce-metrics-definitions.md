---
slug: /ga4-ecommerce-metrics-definitions/
title: "GA4 Purchase-to-View Rate, AOV and Purchaser Rate Explained"
description: "Exact definitions and API names for GA4 purchase-to-view rate, cart-to-view rate, average purchase revenue, ARPU, ARPPU and purchaser rate, with a query."
group: fields
nav: "Ecommerce rate metrics"
order: 9
---

# GA4 Ecommerce Metrics: Purchase-to-View Rate, Average Purchase Revenue and Purchaser Rate

**Purchase-to-view rate is the number of users who purchased a product divided by the number of users who viewed the same product. It is a per-product, user-based rate, not a site conversion rate.** GA4 has several ecommerce ratios that sound alike. The table gives each one its exact definition and API name.

| UI name | API name | Definition | Read it with |
| --- | --- | --- | --- |
| Purchase-to-view rate | `purchaseToViewRate` | Users who purchased a product ÷ users who viewed that product | `itemName`, `itemCategory` |
| Cart-to-view rate | `cartToViewRate` | Users who added a product to cart ÷ users who viewed that product | `itemName`, `itemCategory` |
| Purchaser rate | `purchaserRate` | Share of active users who made at least one purchase | `sessionDefaultChannelGroup`, `deviceCategory`, `date` |
| Average purchase revenue | `averagePurchaseRevenue` | Average purchase revenue across the transaction group of events. This is GA4's average order value | `date`, `sessionDefaultChannelGroup` |
| ARPPU | `averagePurchaseRevenuePerPayingUser` | Purchase revenue per active user who logged a purchase | `date`, `country` |
| ARPU | `averageRevenuePerUser` | Total revenue per active user. Includes ad revenue | `date`, `country` |
| Ecommerce purchases | `ecommercePurchases` | Count of `purchase` events | Session dimensions |
| Transactions | `transactions` | Count of transaction events with purchase revenue, including refunds | Session dimensions |
| Total purchasers | `totalPurchasers` | Users who logged a purchase event in the period | Session or user dimensions |
| First time purchasers | `firstTimePurchasers` | Users who completed their first purchase | Session or user dimensions |

All the rate metrics come back as fractions. `0.0312` means 3.12%.

## Which one is "conversion rate"?

GA4 has no single field with that name. Pick the one that fits the question:

- **Share of visits that bought:** divide `ecommercePurchases` by `sessions`, or mark `purchase` as a key event and read `sessionKeyEventRate`.
- **Share of people who bought:** `purchaserRate`.
- **Share of product viewers who bought that product:** `purchaseToViewRate`.

Say which one you used. The three numbers can differ by a factor of ten on the same store.

## How do I find average order value?

Read `averagePurchaseRevenue`. To check it, divide `purchaseRevenue` by `transactions` for the same period; the two should agree closely.

```json
{
  "dimensions": ["sessionDefaultChannelGroup"],
  "metrics": ["purchaseRevenue", "transactions", "averagePurchaseRevenue", "purchaserRate"],
  "date_range_start": "28daysAgo",
  "date_range_end": "yesterday"
}
```

Read the store-wide value from the response `totals`. Do not average the channel rows: a rate is not additive.

## Which fields cannot go in the same request?

Item dimensions and session metrics. `itemName` with `sessions` fails. Run product questions (`itemName` with `itemsViewed`, `itemsAddedToCart`, `itemsPurchased`, `itemRevenue`, `purchaseToViewRate`) separately from channel questions.

```text
Request 1: itemsViewed, itemsAddedToCart, itemsPurchased, itemRevenue, cartToViewRate and purchaseToViewRate by itemName, last 28 days, top 25 by itemRevenue.
Request 2: purchaseRevenue, transactions, averagePurchaseRevenue and purchaserRate by sessionDefaultChannelGroup, same dates.
List products with many views and a purchaseToViewRate below half the store median, and the channel with the highest averagePurchaseRevenue.
```

## FAQ

### What is purchase-to-view rate in GA4?
The number of users who purchased a product divided by the number of users who viewed the same product. The API name is `purchaseToViewRate`.

### What is average purchase revenue in GA4?
The average revenue per transaction. It is GA4's average order value. The API name is `averagePurchaseRevenue`.

### How do I get ecommerce conversion rate from the GA4 API?
Divide `ecommercePurchases` by `sessions` for a session-based rate, or read `purchaserRate` for a user-based rate.

### Why is purchaseToViewRate empty?
The property does not send `view_item` and `purchase` events with an `items` array, or the request has no item dimension to group by.

## Related Guides

- Pull these metrics from your AI client: [Google Analytics MCP server](/)
- Full store analysis: [Ecommerce analysis skill](/skills/ecommerce-analysis/)
- Why item and session fields clash: [The four GA4 scopes](/ga4-scopes-user-session-event-item/)
- Key events and rates: [conversions vs keyEvents](/ga4-conversions-vs-keyevents/)

Source: Google Analytics Data API, "API dimensions and metrics", checked 19 Dec 2026.
