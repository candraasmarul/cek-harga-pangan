# Is this price fair? Food prices in 111 Indonesian cities

[Baca dalam bahasa Indonesia](README.md)

Type in a food price you saw at the market. The app tells you whether it is cheap, fair, or expensive for your city, and how often prices like that rose or fell one month later.

**[Open the app](https://candraasmarul.github.io/cek-harga-pangan/)** (in Indonesian)

![The app: shallots at Rp35,000 per kg in Bandung, with the scale needle pointing to cheap](gambar/aplikasi.png)

| | |
|---|---|
| Data | 58,947 monthly prices from the World Food Programme: 7 foods, 111 cities and regencies, January 2020 to November 2026 |
| Rule | One number: today's price compared with the median of the past 12 months in the same city |
| Accuracy | Cities flagged by the rule went on to rise about twice as often as cities in general, but more than half of the flags were still wrong |
| The real test | Warnings for January 2027 were saved on 25 December 2026, before the prices were known, and will be scored as they are |

## How accurate is it?

Each month, the 20 cities priced furthest below their usual level are flagged "likely to rise", and the 20 furthest above it "likely to fall". The flags are checked against prices one month later, over 21 months between December 2024 and November 2026. The rule may only see data up to the month in which the flag is made.

![Share of correct flags for four foods, compared with all cities](gambar/rapor.png)

*Left: flagged cities that rose by more than 10% (orange) against all cities (grey). Right: the same for falls (blue). From top to bottom: shallots, garlic, eggs, chicken.*

## Findings

- **Prices far from their usual level tend to move back.** This is the strongest signal in the data, and one number captures it.
- **More complex models add almost nothing.** Logistic regression and gradient boosting with ten features lose to or tie with the rule for shallots, garlic, and eggs. Chicken is the exception: logistic regression is right 34% of the time, the one-number rule 28%.
- **Price spikes arrive together.** For shallots, 63% of all spikes happened in the 16 months when more than half of the cities rose at once. Earlier prices say almost nothing about when such a wave begins.
- **The probabilities can be off, and the app says so.** When shallots were labelled cheap, the predicted chance of a rise was 39%. In reality it was 22%.
- **Today's price has to be typed in.** With today's price, a reference that is 6 months old still works. If the price is old as well, the advantage quickly disappears.

## Limitations

- The rule compares cities with each other. It does not know when the national price will turn.
- Up to January 2024 the data are monthly averages. Since June 2024 they are prices from a single day each month, so the two periods are not fully comparable.
- WFP data often arrive late, and were once more than a year behind.
- Chilli is not included yet, because its data are missing from June 2024 to June 2026.
- The notebook does not explain why prices rise.

## What is in this folder

| File | Contents |
|---|---|
| `docs/` | The app. Open `docs/index.html` in a browser, no server needed |
| `analisis.ipynb` | Data problems, spike patterns, backtest, model comparison, and calibration, with all outputs saved |
| `harga.py` | All calculations: usual price, labels, probabilities, backtest, and monthly log |
| `test_harga.py` | Checks, including one that the backtest does not look into the future |
| `catatan/` | Dated warnings, one file per month. Existing files are never rewritten |
| `data/harga.csv.gz` | The data used by the notebook, frozen at November 2026 |
| `.github/workflows/perbarui.yml` | Publishes the app on every change. Started by hand with **Run workflow**, it also downloads new data and saves next month's warnings |

The app, notebook, code comments, and chart labels are in Indonesian.

**Methods:** pandas, walk-forward validation, bootstrap by month, precision and recall, probability calibration, logistic regression and gradient boosting as baselines, GitHub Actions, plain HTML and JavaScript.

## How to run it

1. Install the libraries with `pip install -r requirements.txt`. Anaconda already has them.
2. Open `analisis.ipynb` in Jupyter and run all cells. It takes one to a few minutes.
3. To refresh the app's data, run `python harga.py`. It downloads about 52 MB.
4. To check the calculations, run `python test_harga.py`.

## Data source and credits

[Indonesia – Food Prices](https://data.humdata.org/dataset/wfp-food-prices-for-indonesia) by the World Food Programme, licensed under [CC BY-IGO](https://creativecommons.org/licenses/by/3.0/igo/), based on data from BPS (Statistics Indonesia) and PIHPS Bank Indonesia. Market prices are averaged per city here, and only 7 foods are used. WFP is not involved in this project.

The code, app, and notebook were made by Candra Asmarul with help from Claude (AI).
