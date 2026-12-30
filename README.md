# U.S. Woven Apparel Chokepoint Simulator (HS Chapter 62)

Dear Reader,

i'm Silvia and welcome to my project!


## introduction 

This is a quick deterministic accounting visualizer built with Streamlit, Pandas, and Altair. The goal is to input data on import concentration and see how changes in supplier shocks and different maritime chokepoints could change these import volumes. 

I focused on U.S. woven apparel import concentration (HS Chapter 62). You could find the input data in **trade_flows.csv**. Data is in the format of `partner`,`import_usd`, `primary_corridor`, `alt_corridor`, `extra_days_if_rerouted`. *For my current version, the data is still random numbers, but I could import official data later!*


## explaining what this website does

If you go to the small panel on the left you see two shock types:

1. **Corridor Chokepoint**: Here you can multi-select from the five main maritine chokepoints.
2. **Supplier Shock**: These are the countries that these goods get imported from. For my current version this is single-select.

(**Corridor-aware rerouting**: When you're in Supplier Shock mode, you could also block reroutes into this supplier's primary corridor to exclude absorbing rerouted volume.)

After you choose the scope of changes, you can use the toggles below for **Import Cut** or **Partial Rerouting**. After your imports get cut, some of that cut ends up rerouting to other suppliers, but some just get lost forever, which is why I put in two toggles. 

Then we can go to the right and check the reallocated results. 

1. **Exposed Share**: How much of the baseline U.S. import is in the shock you selected.
2. **Baseline HHI**: HHI stands for Herfindahl-Hirschman Index. A higher HHI means the import is dominated by a few suppliers, and a lower HHI means it is more evenly spread. So this calculates market concentration.
3. **Post-Shock HHI**: How your disruption influences HHI, as well as how many points it changed by.
4. **Unrecovered Shortfall**: How much partial rerouting led to baseline imports that were just lost.
5. **Estimated Transit Delay**: Rerouting changes shipping friction, so this calculates how many extra days are added on average. 

Then, you could scroll down and check how your disruption changed each market share. There's a Market Share Comparison chart and Supplier & Corridor Breakdown table.


## the math

This tool doesn't use machine learning or very complex trade models (yet!). It's more like a reallocation, which is a good baseline model of what might happen. 

From the **trade_flows.csv** document, you see each `partner` and their import values `import_usd`. Across partners $i$, given baseline import values $m_i$:

Total baseline imports is $M_0 = \sum_i m_i$.

Exposed share (baseline) for each partner is calculated by $s_i = \frac{m_i}{M_0}$.

HHI is calculated by $\text{HHI}_0 = 10{,}000 \sum_i s_i^2$.

When you toggled the bars on the left, the cut rate is $c = \text{cut}\_\text{pct} / 100$ and the reroute rate is $r = \text{reroute}\_\text{pct} / 100$.

Then there's a Boolean set of rows for the partner you selected in Supplier Shock or the partner(s) in Corridor Chokepoint denoted in my codes as $D$ or `disrupted_mask`.

After the shock, the partner lost $\text{lost}_i = c \cdot m_i$. The total lost vollume is $L = \sum_{i \in D} \text{lost}_i$. And for that partner, $m_i^\text{post} = m_i - \text{lost}_i$ for $i \in D$. 

Now we have `blocked_corridors` that we use another set $B$ to denote. Then, each partner whose primary corridor is not in $B$ goes in $E$, or `eligible_reroute_mask`. In the process of reallocating, we are dealing with a pool size of $M_E = \sum_{j \in E} m_j$.

If every supplier sits on a closed corridor, the rerouting $R$ is blocked. That is, if $L > 0$, $r > 0$, and $M_E \leq 0$, then $R = 0$. Otherwise, $R = r \cdot L$.

We use proportional allocation, so for each partner $j \in E$, $m_j^{\text{post}} = m_j + R \cdot \frac{m_j}{M_E}$.

After the shock, total import volume is $M^{\text{post}} = \sum_i m_i^{\text{post}}$. The unrecovered shortfall is $\left(1 - \frac{M^{\text{post}}}{\sum_i m_i}\right) \times 100\%$. 

The post-shock market share for each supplier is $s_i^{\text{post}} = \frac{m_i^{\text{post}}}{M^{\text{post}}}$. And finally, their HHIs are $\text{HHI}_{\text{post}} = 10{,}000 \sum_i (s_i^{\text{post}})^2$.

Calculating transit delay draws data from `extra_days_if_rerouted`, which we denote as $d_i$. When $L > 0$ and $r > 0$, and then uses the formula $r \cdot \frac{\sum_{i \in D} \text{lost}_i \cdot d_i}{L}$.

## local setup & run

First of all, customize your data in **trade_flows.csv** and (if you're artsy enough) the design of the website in **styles.py**. Find my code in **app.py**. 

Then, run the following on your terminal: 

```
python -m venv .venv
source .venv/bin/activate
pip install streamlit pandas altair
streamlit run app.py
```


## final notes

I might update this website with more features later! Let me know if you have any comments.

This project is open source under the mit license. you're free to use, modify, and share it -- just keep the original credit (link back to my website, credit my github page, etc).

---

Sincerely,

Zhenya Lu (Silvia)

December 30, 2026
