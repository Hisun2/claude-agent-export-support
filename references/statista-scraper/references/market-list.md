# Available Markets

This is a reference list of markets available on Statista. The complete list is stored in `market_list.json` in the project root.

## Sample Markets

### Alcoholic Drinks
- Beer
- Alcoholic Beer
- Non-Alcoholic Beer
- Spirits
- Whisky
- Vodka
- Rum
- Gin
- Wine
- Red Wine
- White Wine
- Champagne

### Non-Alcoholic Drinks
- Coffee
- Tea
- Soft Drinks
- Juice
- Energy Drinks
- Bottled Water

### Food
- Cheese
- Chocolate
- Meat
- Dairy Products
- Snacks

## Usage

To see the complete list, refer to the `market_list.json` file in the project root directory. The JSON structure contains:

```json
{
  "id": 10010000,
  "name": "Beer",
  "abbreviation": "alcoholic-drinks/beer"
}
```

Use the exact `name` field when specifying markets in the scraper.
