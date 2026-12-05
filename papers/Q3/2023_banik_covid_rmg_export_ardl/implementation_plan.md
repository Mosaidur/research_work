# Implementation plan: Banik (2023), COVID-19 effect on RMG exports via credit growth and trade openness (ARDL bounds)

**Evidence status: ABSTRACT-ONLY access** (journal landing page). Known: ARDL bounds test in error-correction form; monthly June 2009 to August 2020; variables credit growth, trade openness, RMG exports; short-run negative pandemic effect, positive long-run via the channels. Unknown: exact variable construction, lag selection, dummy design, diagnostics, interaction terms. Items marked [FULL-TEXT] need confirmation.

## 1. Goal of adapting this paper
- Extend the aggregate RMG ARDL to country-wise and HS-level COVID impact, extend the sample to FY2026 (including 2024 unrest), and quantify forecast error due to shocks.
- Use ARDL as an aggregate RMG benchmark and COVID window as a stress test.

## 2. Data required and mapping to EPB fields
- EPB: monthly RMG exports (HS61+62+63) in US$ total and by destination group; sample Jul 2010 (EPB start) to latest month. The paper's June 2009 start is NOT covered by EPB (gap of ~1 year).
- External monthly: private-sector credit growth (Bangladesh Bank), trade openness (monthly (X+M)/GDP proxy; GDP monthly not available, so use a proxy [FULL-TEXT: how author builds it]), COVID dummy/stringency index (Oxford OxCGRT), 2024 unrest dummy.
- Fiscal-month index used for seasonality; calendar month needed for alignment with credit data.

## 3. Preprocessing specific to this method
1. De-cumulate EPB to monthly; sum RMG; log transform; check consistency with Bangladesh Bank/EPB monthly totals.
2. Seasonal adjustment (X-13/STL) or seasonal dummies since ARDL requires careful seasonal handling.
3. Construct pandemic variable: step dummy from Mar/Apr 2020, pulse dummies for Apr-Jun 2020, plus 2024 unrest (Jul-Aug 2024).
4. Unit-root tests (ADF/PP/KPSS, plus Zivot-Andrews) to confirm no I(2) variables, as bounds test requires I(0)/I(1).

## 4. Method/model implementation steps
1. Specify ARDL(p,q1,q2,q3) for ln RMG with credit growth, openness, pandemic dummy; select lags by AIC/BIC (max 6-12 for monthly).
2. Pesaran-Shin-Smith bounds F-test (cases II/III), with Narayan small-sample critical values; if cointegrated, estimate unrestricted ECM: dlnRMG = c + a*ECT(-1) + short-run terms + gamma*COVID.
3. Report long-run multipliers (delta method), speed of adjustment, short-run COVID effect.
4. Extension A: country-group ARDL (EU, US, UK, Canada, Rest) and HS-chapter ARDL (61, 62, 63) to compare COVID effects.
5. Extension B: forecast model comparison: ARDL vs SARIMAX vs LightGBM with intervention dummies; quantify forecast error in COVID window with/without dummies.
6. Extension up to FY2026 with additional regime dummies; recursive estimation for parameter stability.

## 5. Validation design
- Diagnostics: Breusch-Godfrey, Breusch-Pagan, Jarque-Bera, Ramsey RESET, CUSUM and CUSUMSQ.
- Out-of-sample: train to Feb 2020 then forecast Mar 2020-Dec 2021 (shock test), plus rolling-origin 12-month horizons; metrics RMSE, MASE, WAPE; DM test.
- Quantify shock-attributable error: error(model without dummy) minus error(with dummy).

## 6. Libraries/tools
- Python: statsmodels (ARDL, UECM in statsmodels.tsa.ardl), statsforecast, lightgbm, pandas. R: ARDL, dynlm, urca, forecast.

## 7. Risks and data limitations
- Credit and openness are monthly proxies; openness lacks monthly GDP.
- Only post-2010 EPB sample; limited pre-COVID observations per country x HS.
- Dummy-based identification of pandemic confounds with global demand and price shocks; no firm-level channel data.
- Multiple shocks in the extended sample (2024) complicate the single-dummy approach.

## 8. Effort estimate and deliverables
- 6 to 8 days: data/proxies 2d; aggregate ARDL 1-2d; country/HS extension 2d; forecast shock tests 1d; write-up 1d.
- Deliverables: monthly RMG panel with covariates, ARDL tables, country/HS COVID effect comparison, shock-error table.

## 9. What to confirm in the full text
- Definitions: credit growth (sector, nominal/real), openness construction, RMG export measure.
- ARDL lag order, bounds-test case, critical values, long- and short-run coefficients.
- How the COVID effect is coded (dummy, interaction with channels) and whether channels are interacted.
- Diagnostic results and sample treatment of seasonality.
- Scimago quartile (Q3 claimed).
