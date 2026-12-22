"""The Bitcoin mission page (English). The historic text is supplied by the importer."""
import re

# GUS annual consumer price index, previous year = 100 (stat.gov.pl, "Roczne wskazniki cen
# towarow i uslug konsumpcyjnych od 1950 r." (Statistics Poland)). Checked against the live table on 2026-11-06.
GUS_CPI = {1995: 127.8, 1996: 119.9, 1997: 114.9, 1998: 111.8, 1999: 107.3, 2000: 110.1,
           2001: 105.5, 2002: 101.9, 2003: 100.8, 2004: 103.5, 2005: 102.1, 2006: 101.0,
           2007: 102.5, 2008: 104.2, 2009: 103.5, 2010: 102.6, 2011: 104.3, 2012: 103.7,
           2013: 100.9, 2014: 100.0, 2015: 99.1, 2016: 99.4, 2017: 102.0, 2018: 101.6,
           2019: 102.3, 2020: 103.4, 2021: 105.1, 2022: 114.4, 2023: 111.4, 2024: 103.6,
           2025: 103.6}


def chain(first, last):
    """Price multiplier across first..last (annual averages, indices chained)."""
    out = 1.0
    for year in range(first, last + 1):
        out *= GUS_CPI[year] / 100
    return out


def _fmt(pct):
    return f'{pct:+.1f}%'


def _cpi_chart():
    """Inline SVG: annual inflation 1995-2025 (index - 100), orange bars at 10% and above."""
    scale, base, pitch, bar = 3.6, 124, 12.5, 9
    bars, years = [], list(GUS_CPI)
    for i, year in enumerate(years):
        pct = round(GUS_CPI[year] - 100, 1)
        h = abs(pct) * scale
        y = base - h if pct >= 0 else base
        cls = ' class="hi"' if pct >= 10 else ''
        bars.append(f'<rect{cls} x="{i * pitch + 1:.1f}" y="{y:.1f}" width="{bar}" '
                    f'height="{max(h, 0.6):.1f}"><title>{year}: {_fmt(pct)}%</title></rect>')
    anchors = {1995: ('start', 1.0), 2005: ('middle', 10 * pitch + 5.5), 2015: ('middle', 20 * pitch + 5.5),
               2025: ('end', 30 * pitch + 10.0)}
    ticks = ''.join(f'<text x="{x:.1f}" y="{base + 24}" text-anchor="{a}">{y}</text>' for y, (a, x) in anchors.items())
    guide = (f'<line x1="0" x2="390" y1="{base - 10 * scale:.1f}" y2="{base - 10 * scale:.1f}" '
             f'stroke="#8F6400" stroke-width=".8" stroke-dasharray="3 3"/>')
    labels = (f'<text x="{0 * pitch + 1:.1f}" y="{base - 27.8 * scale - 5:.1f}">27.8%</text>'
              f'<text x="{years.index(2022) * pitch - 6:.1f}" y="{base - 14.4 * scale - 5:.1f}">14.4%</text>')
    return (f'<svg viewBox="0 0 390 152" role="img" aria-labelledby="cpi-t cpi-d">'
            f'<title id="cpi-t">Inflation in Poland, annual average, 1995-2025</title>'
            f'<desc id="cpi-d">The bars show the year-on-year rise in prices according to GUS (Statistics Poland): 27.8% in 1995, '
            f'below 5% from 2003 to 2021, 14.4% in 2022, 11.4% in 2023 and 3.6% in 2025.</desc>'
            f'<line x1="0" x2="390" y1="{base}" y2="{base}" stroke="currentColor" stroke-width=".6"/>'
            + guide + ''.join(bars) + labels + ticks + '</svg>')


def render(base, original):
    """Render the mission and the original 2022 text without modifying the latter."""
    chart = _cpi_chart()
    html = f'''<article class="mpage">
<header class="mission__hero">
  <p class="kicker">Our mission · Bitcoin Only</p>
  <h1>Why Bitcoin?</h1>
  <p class="mission__standfirst">Money is too important to depend only on someone's promise.</p>
  <p class="lede">We believe everyone should be able to save, hold and send value on their own terms. Bitcoin gives us a tool to try. You don't have to take our word for it: its rules can be checked.</p>
  <nav class="mission__nav" aria-label="On this page"><a href="#pieniadz">The problem with money</a><a href="#jak-dziala">How it works</a><a href="#wolnosc">Freedom</a><a href="#bitcoin-only">Why Bitcoin Only</a><a href="#pytania">Hard questions</a><a href="#misja">Our mission</a></nav>
</header>
<section class="mission__section" id="pieniadz">
  <div class="mission__label">Starting point</div><div class="mission__content">
  <h2>Saving should not be a race.</h2>
  <p>You work, you put money aside, and years later the same amount buys less. That doesn't have to mean someone took the zlotys from your account: their purchasing power changed. Inflation doesn't hit everyone the same way, and savers don't decide directly how much money is created.</p>
  <p>Poland knows this subject up close. Below are a few facts from official and academic sources. For every number we say where it comes from and what exactly it means.</p>
  <div class="mission__stats">
    <div><strong>×4.04</strong><h3>Prices 1995–2025</h3><p>A basket of goods that cost PLN 100 on average in 1995 cost about PLN 404 in 2025. Put differently: PLN 100 in 2025 buys what about PLN 25 bought in 1995. This is our own conversion from the annual GUS (Statistics Poland) indices (annual averages, rounded).</p></div>
    <div><strong>+27%</strong><h3>Two years: 2022 and 2023</h3><p>According to GUS, average annual prices rose by 14.4% in 2022 and by 11.4% in 2023. Together that gives about 27% (1.144 × 1.114).</p></div>
    <div><strong>10,000 : 1</strong><h3>The 1995 redenomination</h3><p>On 1 January 1995 the new zloty replaced 10,000 old zlotys. The smallest amount exchanged was 100 old zlotys, which is 1 grosz (a hundredth of a zloty). <a href="https://nbp.pl/pytania-i-odpowiedzi/" rel="noopener">National Bank of Poland ↗</a></p></div>
    <div><strong>685.8</strong><h3>The year 1990</h3><p>The GUS index for 1990 (previous year = 100): prices were on average 6.9 times higher than in 1989. The year before, the index was 351.1.</p></div>
  </div>
  <figure class="mission__chart">
    {chart}
    <figcaption>Inflation in Poland, annual average, 1995–2025 (year-on-year price rise). Dashed line: 10%. Bars at 10% and above are highlighted in colour. In 2023: 11.4%. <a href="https://stat.gov.pl/obszary-tematyczne/ceny-handel/wskazniki-cen/wskazniki-cen-towarow-i-uslug-konsumpcyjnych-pot-inflacja-/roczne-wskazniki-cen-towarow-i-uslug-konsumpcyjnych" rel="noopener">GUS table (Statistics Poland) ↗</a></figcaption>
  </figure>
  <h3>Three stops in history</h3>
  <ol class="mission__timeline">
    <li><b>1517</b><span>Nicolaus Copernicus writes the first version of his treatise on money, <em>Meditata</em>. About a new, worse coin introduced alongside the old, better one, he wrote that it “infected the old one but, so to speak, drove it out of circulation”. <a href="https://ekonomista.pte.pl/pdf-155587-82416?filename=Znaczenie-traktatu-moneta.pdf" rel="noopener">Quoted from: M. Bochenek, Ekonomista 2017 (in Polish) ↗</a></span></li>
    <li><b>1923–24</b><span>Hyperinflation. At the end of September 1923 one dollar cost 75.8 thousand Polish marks, and by mid-January 1924 it was already 9.8 million. In 1924 the Grabski reform introduced the zloty, exchanged for 1.8 million Polish marks. This is a warning from history, not a forecast for today. <a href="https://dzieje.pl/aktualnosci/rocznica-reformy-walutowo-skarbowej-premiera-w-grabskiego" rel="noopener">dzieje.pl (in Polish) ↗</a> · <a href="https://ipn.gov.pl/pl/historia-z-ipn/215844,Reforma-walutowa.html" rel="noopener">IPN, Institute of National Remembrance (in Polish) ↗</a></span></li>
    <li><b>1971</b><span>US President Richard Nixon ends the convertibility of the dollar into gold. The decision soon ends the Bretton Woods system. <a href="https://www.federalreservehistory.org/essays/gold-convertibility-ends" rel="noopener">Federal Reserve History ↗</a></span></li>
  </ol>
  <p>Today the National Bank of Poland (NBP) keeps an inflation target of 2.5% with a band of ±1 percentage point (for 2026). With constant inflation of 2.5% a year, prices double after about 28 years (this is our own calculation: ln 2 / ln 1.025). This is not an accusation, just arithmetic: central banks deliberately accept a slow rise in prices, and Bitcoin proposes a different compromise. <a href="https://www.pb.pl/nbp-utrzymuje-w-2026-r-cel-inflacyjny-25-proc-z-przedzialem-1-pkt-proc-1249318" rel="noopener">NBP target, PAP news agency (in Polish) ↗</a></p>
  <p>We don't claim that every price rise has a single cause, or that Bitcoin will solve all the problems of the economy. We are asking something simpler: <strong>can we also have money whose issuance rules are public and hard to change at will?</strong></p>
</div></section>
<section class="mission__section" id="jak-dziala"><div class="mission__label">The proposal</div><div class="mission__content">
  <h2>Open rules instead of a promise.</h2>
  <p>Bitcoin is both a network for sending value and bitcoin, its digital money. Transactions are recorded in a shared ledger, and participants can check for themselves that the rules are followed. There is no bank that keeps this book on its own. <a href="https://bitcoin.org/en/how-it-works" rel="noopener">How Bitcoin works ↗</a></p>
  <div class="mission__principles">
    <div><strong>21 million</strong><h3>Predictable supply</h3><p>The current rules limit issuance to just under 21 million bitcoins. The issuance of new coins shrinks over time. This is a rule enforced by participants, not a guarantee of any future price.</p></div>
    <div><strong>100 million</strong><h3>Small parts</h3><p>One bitcoin divides into 100 million satoshis, or sats. You don't need to own a whole coin.</p></div>
    <div><strong>Check it yourself</strong><h3>Verification</h3><p>Running your own node lets you check the network's rules. The code and the transaction history are public, although using the network doesn't require running a node.</p></div>
  </div>
  <p class="mission__source"><a href="https://bitcoin.org/en/faq" rel="noopener">Source: Bitcoin.org, questions and answers ↗</a></p>
  <h3>Rules you can check</h3>
  <dl class="mission__rules">
    <div><dt>210,000 blocks</dt><dd>Every this many blocks the miner's reward is cut in half, roughly every 4 years. It started at 50 BTC. The latest halving was on 20 April 2024 (block 840,000): the reward fell from 6.25 to 3.125 BTC.</dd></div>
    <div><dt>10 minutes</dt><dd>The target time between blocks. Every 2016 blocks (about 2 weeks) the network adjusts the mining difficulty to keep that time.</dd></div>
    <div><dt>21,000,000 BTC</dt><dd>The upper limit of supply, written in the code as the constant <code>MAX_MONEY</code>. One bitcoin is 100,000,000 satoshis.</dd></div>
    <div><dt>3 January 2009</dt><dd>The date of the first block. It contains the headline from The Times: “Chancellor on brink of second bailout for banks”.</dd></div>
    <div><dt>about 20,000</dt><dd>That is how many nodes reachable from outside the Bitnodes service counted on 6 November 2026. It is not the number of users, only of computers that can be found on the network and asked for data.</dd></div>
  </dl>
  <p class="mission__source">Sources: Bitcoin Core v28.0 code: <a href="https://github.com/bitcoin/bitcoin/blob/v28.0/src/kernel/chainparams.cpp" rel="noopener">chainparams.cpp</a>, <a href="https://github.com/bitcoin/bitcoin/blob/v28.0/src/validation.cpp" rel="noopener">validation.cpp</a>, <a href="https://github.com/bitcoin/bitcoin/blob/v28.0/src/consensus/amount.h" rel="noopener">amount.h</a> · <a href="https://wearebitcoin.org/news/2024/04/20/fourth-halving" rel="noopener">2024 halving ↗</a> · <a href="https://bitnodes.io/api/v1/snapshots/latest/" rel="noopener">Bitnodes ↗</a></p>
  <blockquote class="mission__quote">“The root problem with conventional currency is all the trust that's required to make it work.”<cite>Satoshi Nakamoto, 11 February 2009. <a href="https://satoshi.nakamotoinstitute.org/posts/p2pfoundation/1/" rel="noopener">P2P Foundation post ↗</a></cite></blockquote>
  <h3>Where does security come from?</h3>
  <p>Miners spend energy to propose blocks in a process called proof of work. Nodes independently check that blocks follow the rules. Changing history would require redoing the work for the altered blocks and catching up on the ones that follow; still, security is not a magic guarantee against every attack. <a href="{base}/bitcoin-whitepaper/en/">Read the white paper →</a></p>
  <h3>Your keys, your responsibility</h3>
  <p>A wallet you control yourself lets you sign transactions without handing your keys to an exchange. That is an important difference: in 2022 the Celsius platform halted withdrawals and then filed for bankruptcy. Self-custody has risks too: losing your recovery phrase backup or having your keys stolen can mean losing your funds. <a href="https://dfr.vermont.gov/consumer-alert/celsius-network-files-chapter-11-bankruptcy" rel="noopener">Regulator's notice on Celsius ↗</a></p>
  <p>Your own wallet makes it harder for an intermediary to block you, but it doesn't make anyone invisible and doesn't guarantee protection from coercion or confiscation. <a href="https://www.ourcommons.ca/documentviewer/en/44-1/FINA/report-5/page-54" rel="noopener">Canada's House of Commons on wallets ↗</a></p>
</div></section>
<section class="mission__section" id="wolnosc"><div class="mission__label">Why it matters</div><div class="mission__content">
  <h2>Access to money is sometimes someone else's decision.</h2>
  <p>Day to day, a bank account simply works. But we know of cases where access to accounts was restricted overnight. We don't judge who was right here. We show that it happens.</p>
  <div class="mission__stats mission__cases">
    <div><strong>Canada, 2022</strong><p>A Department of Finance official told members of parliament that up to 210 accounts holding about CAD 7.8 million were frozen under the financial provisions of the Emergencies Act. <a href="https://www.cbc.ca/news/politics/emergency-bank-measures-finance-committee-1.6360769" rel="noopener">CBC ↗</a></p></div>
    <div><strong>Nigeria, 2020</strong><p>During the #EndSARS protests the Feminist Coalition's bank account was closed, and the organisation began accepting bitcoin. <a href="https://www.coindesk.com/tech/2020/10/16/nigerian-banks-shut-them-out-so-these-activists-are-using-bitcoin-to-battle-police-brutality" rel="noopener">CoinDesk ↗</a> According to Human Rights Watch, on 5 November the central bank obtained an order to freeze 20 accounts in five banks for three months, and it had applied on 20 October, a few days after the first accounts were blocked. <a href="https://www.hrw.org/news/2020/11/13/nigeria-punitive-financial-moves-against-protesters" rel="noopener">HRW ↗</a></p></div>
    <div><strong>Ukraine, 2022</strong><p>On 26 February the Ukrainian government published addresses for donations in bitcoin and ether. A deputy minister for digital transformation said crypto donations were approaching $100 million, but cautioned that they don't play a “main” role in the country's overall economy. <a href="https://decrypt.co/94712/crypto-helping-ukraine-russia-invasion-deputy-minister" rel="noopener">Decrypt ↗</a></p></div>
  </div>
  <p>According to the Human Rights Foundation, in 2025 76% of the world's population lived under authoritarian regimes. <a href="https://hrf.org/latest/2025-annual-report/" rel="noopener">HRF ↗</a> That doesn't mean Bitcoin protects against every form of coercion: a self-custody wallet makes it harder for an intermediary to block you, but transactions are public, and courts can order a person who can be identified to hand over funds.</p>
</div></section>
<section class="mission__section" id="bitcoin-only"><div class="mission__label">Our position</div><div class="mission__content">
  <h2>Why Bitcoin Only?</h2>
  <p>We don't use the word “crypto” as a promise that all projects work the same way. In our view it is worth telling an open monetary network apart from a token whose rules, issuance or access depend on a company or a narrow group. Decentralization is not a switch: you have to ask who proposes changes, who accepts them and who can verify them.</p>
  <p>An example: in 2022 Ethereum moved to proof of stake and changed how ETH is issued. Tether, for its part, describes a policy of freezing specified wallets holding its token. This is not proof that every other solution is useless. It shows that they have different rules and different points of control. <a href="https://ethereum.org/roadmap/merge/issuance/" rel="noopener">Ethereum on the issuance change ↗</a> · <a href="https://tether.io/news/tether-introduces-new-policy-to-strengthen-ecosystem-security/" rel="noopener">Tether on freezing ↗</a></p>
  <p>That is why we focus on Bitcoin and don't promote one more coin after another. We don't sell a token or promise profits. We understand maximalism as an emphasis on money whose rules can't easily be imposed on others, not as an obligation to agree with us on everything.</p>
  <p>The dispute over block size also showed that changes require social acceptance: participants don't have to run software with rules they don't want. There are different interpretations of that dispute. <a href="https://blog.lopp.net/reflections-upon-bitcoins-block-size-debate" rel="noopener">Jameson Lopp on both perspectives ↗</a></p>
</div></section>
<section class="mission__section" id="pytania"><div class="mission__label">No sweeping under the rug</div><div class="mission__content">
<h2>Hard questions are needed.</h2>
<div class="mission__faq">
<details><summary>Energy: doesn't Bitcoin waste it?</summary><p>It uses a lot and it has an impact on the environment. A 2025 Cambridge study put annual consumption at 138 TWh, about 0.5% of the world's electricity use. The same analysis classed 52.4% of the energy as sustainable, counting nuclear power. These are estimates based on sample data, not a measurement of every miner. In our view the cost of energy has to be weighed against the value of the security of an open network; that is a judgment open to debate. <a href="https://www.jbs.cam.ac.uk/2025/cambridge-study-sustainable-energy-rising-in-bitcoin-mining" rel="noopener">Cambridge study ↗</a></p></details>
<details><summary>Is Bitcoin stable and safe for savings?</summary><p>Price volatility is high: it can fall and rise sharply. According to an analysis by 21Shares (a company that issues crypto funds, so not an unbiased source) annual volatility reached a record 181% in 2013, and in 2025 it fell as low as 23%. <a href="https://www.21shares.com/en-eu/insights/how-volatile-is-bitcoin" rel="noopener">21Shares ↗</a> Bitcoin doesn't guarantee a profit or the preservation of purchasing power over any chosen period. You can also fall victim to a scam or lose your keys. Learn at your own pace and don't risk money whose loss would be a disaster for you. This is not investment advice.</p></details>
<details><summary>Isn't it mainly used by criminals?</summary><p>Like other forms of money, it is sometimes used for crime, but also for legal payments and saving. Transactions on the main chain are public; Bitcoin doesn't provide automatic anonymity. According to Chainalysis, addresses linked to illicit activity received at least $154 billion in 2025, which is less than 1% of all crypto transactions. This is data about the whole crypto market, not only Bitcoin, and “at least” means it is only what could be identified. <a href="https://www.chainalysis.com/blog/2026-crypto-crime-report-introduction/" rel="noopener">Chainalysis ↗</a> For comparison, the UN estimates that 2–5% of global GDP, or $800 billion to $2 trillion, is laundered every year worldwide. <a href="https://www.unodc.org/unodc/rs/money-laundering/overview.html" rel="noopener">UNODC ↗</a> These figures were produced with different methods, so treat them as an order of magnitude, not a precise comparison. <a href="https://bitcoin.org/en/faq" rel="noopener">Bitcoin.org on privacy ↗</a></p></details>
<details><summary>Is Bitcoin suitable for everyday payments?</summary><p>The main chain has limited throughput, and fees and confirmation times vary. Lightning uses payment channels outside the main chain to make faster, smaller payments easier. Different wallets have different trade-offs: sometimes you control the keys yourself, and sometimes you entrust them to an operator. <a href="https://help.blockstream.com/education/glossary/lightning-network" rel="noopener">How Lightning works ↗</a></p></details>
<details><summary>How is tax handled in Poland?</summary><p>According to the podatki.gov.pl site (the Polish tax authority's portal, updated 24 June 2026), income from the paid disposal of a cryptocurrency, for example selling it for zlotys or paying with it for goods, is taxed at 19% and is reported in the PIT-38 return (the Polish annual tax return for capital gains), filed from 15 February to 30 April of the following year. Exchanging one cryptocurrency for another is not taxed. Acquisition costs have to be shown in the return even if you sold nothing. This is general information, not tax advice: ask an adviser about your own situation. <a href="https://podatki.gov.pl/podatki-osobiste/pit/informacje-podstawowe/co-jest-opodatkowane/zbycie-kryptowalut" rel="noopener">Disposal of cryptocurrencies, podatki.gov.pl (in Polish) ↗</a></p></details>
<details><summary>What about quantum computers?</summary><p>Sufficiently powerful quantum computers could threaten some of the cryptography used today. It isn't known when such technology will be available. The solutions need research and possibly agreement on changes; there is no basis for treating the problem as already solved. <a href="https://www.nist.gov/blogs/taking-measure/quantum-computers-may-put-internet-traffic-risk-nist-safeguarding-computers-new" rel="noopener">NIST on the threat ↗</a></p></details>
</div></div></section>
<section class="mission__section" id="misja"><div class="mission__label">Dwadzieścia Jeden (Twenty-One)</div><div class="mission__content">
<h2>What is our community for?</h2>
<p>We bring Bitcoin closer to people in Poland. We translate materials, share knowledge, meet in cities and build projects. We are part of the TwentyOne network. You don't have to be an expert or buy any bitcoin to start asking questions.</p>
<p>Want to read in Polish? Two books were published by Freedom Publishing: <a href="https://www.swiatksiazki.pl/standard-bitcoina-6711322-ksiazka.html" rel="noopener">“The Bitcoin Standard” by Saifedean Ammous (2020) ↗</a> and <a href="https://www.swiatksiazki.pl/dlaczego-bitcoin-7037940-ksiazka.html" rel="noopener">“Dlaczego Bitcoin” (Why Bitcoin) by Vijay Boyapati (2022) ↗</a>. You can read about the campaign to hand “The Bitcoin Standard” to members of parliament and senators in the <a href="{base}/bitcoin-w-parlamencie/">campaign report</a>.</p>
<p class="cta-row"><a class="btn btn--primary" href="{base}/en/education/">Start with education</a><a class="btn btn--ghost" href="{base}/en/bitcoin-in-poland/">Find the community</a></p>
</div></section>
<section class="mission__section mission__archive" id="oryginalny-tekst"><div class="mission__label">From the archive</div><div class="mission__content">
<h2>Where we started</h2><p>We keep the original 2022 text “Who are we?” by @JesterHodl below. It presents the community's voice at the time and is not an updated description of all the facts.</p>
<details><summary>Expand the original 2022 text</summary><div class="prose">@@ORIGINAL@@</div></details>
</div></section>
</article>'''
    # Keep the link arrow with its neighbour (the Polish one-letter-word rule is not needed in English).
    html = html.replace(' ↗<', '&nbsp;↗<')
    return html.replace('@@ORIGINAL@@', original)
