"""The Appendix: the model, agent by agent.

Each part of the model is told first as a story, then given in symbols in a
bordered box. app.py shows it on its own page (?view=appendix), which the button
at the bottom of the main page opens in a separate browser window. render(ko=True)
shows the Korean version (?view=appendix&lang=ko).
"""

import streamlit as st


def render(ko=False):
    def T(en, kr):
        """The text in the chosen language."""
        return kr if ko else en

    # Any equation still wider than a narrow window scrolls inside its box. The
    # padding absorbs KaTeX's 1-2px overhang, so equations that fit show no scrollbar.
    st.markdown(
        "<style>"
        '[data-testid="stMarkdownContainer"]:has(> .katex-display)'
        " { min-width: 0; max-width: 100%; overflow-x: auto; overflow-y: hidden; }"
        " .katex-display { padding: 0 4px; }"
        "</style>",
        unsafe_allow_html=True,
    )
    IN_SYMBOLS = T("**In symbols**", "**기호로 나타내면**")
    SUBJECT_TO = T(r"subject to", r"제약 조건:")
    LEISURE_VALUE = T(r"\text{value of an hour of leisure, in goods}", r"\text{재화로 잰 여가 한 시간의 가치}")
    WORK_BUYS = T(r"\text{goods an hour of work buys, after taxes}", r"\text{세후에 노동 한 시간으로 살 수 있는 재화}")
    FOC = T(r"**Step 2. First-order conditions.** Set the derivative with respect to each choice to zero.",
            r"**2단계. 1계 조건.** 각 선택변수에 대한 도함수를 0으로 놓습니다.")

    st.title(T("Appendix: The model, agent by agent", "부록: 경제주체별로 본 모형"))
    st.markdown(T(
        """
    Each part of the model is told first as a story, in words only. The box that follows,
    **In symbols**, gives the same part as a formal equation.

    Picture an island whose population adds up to exactly one. On it live four kinds of
    agents. There are **firms**, which make goods. There are **optimizing households**,
    who look ahead, own all the island's private machines, and save for the future. There
    are **hand-to-mouth households**, who own nothing, cannot save or borrow, and spend
    each year's income in that same year. And there is a **government**, which spends,
    builds, and taxes.

    Each of these agents faces its own problem. It wants to do the best it can, but it is
    held back by some constraint. The story of this island is the story of a set of prices
    and quantities at which every agent has solved its own problem at the same moment, and
    at which every market, for labor, for the use of capital, and for goods, balances
    exactly. Economists call that state of affairs an **equilibrium**. In each section
    below, we first tell what an agent wants and what holds it back, which is its
    **problem**, and then what its best choice must look like, which is its **solution**.
    """,
        """
    모형의 각 부분은 먼저 말로만 된 이야기로 설명합니다. 이어지는 **기호로 나타내면** 상자는
    같은 부분을 공식적인 방정식으로 보여 줍니다.

    인구를 모두 더하면 정확히 1이 되는 섬을 떠올려 보세요. 이 섬에는 네 종류의 경제주체가
    삽니다. 재화를 만드는 **기업**이 있습니다. 앞을 내다보고, 섬의 민간 기계를 모두 소유하며,
    미래를 위해 저축하는 **최적화 가계**가 있습니다. 아무것도 소유하지 않고, 저축도 차입도 할 수
    없어 매년의 소득을 그해에 모두 쓰는 **유동성 제약 가계**가 있습니다. 그리고 지출하고, 건설하고,
    세금을 거두는 **정부**가 있습니다.

    각 경제주체는 저마다의 문제에 직면합니다. 할 수 있는 한 최선을 다하고 싶지만 어떤 제약에
    묶여 있습니다. 이 섬의 이야기는 모든 경제주체가 같은 순간에 자신의 문제를 풀고, 노동시장,
    자본 사용 시장, 재화시장의 모든 시장이 정확히 균형을 이루는 가격과 수량의 이야기입니다.
    경제학자들은 이런 상태를 **균형**이라고 부릅니다. 아래 각 절에서는 먼저 경제주체가 무엇을
    원하고 무엇이 그것을 가로막는지, 즉 그 **문제**를 말하고, 이어서 최선의 선택이 어떤 모습이어야
    하는지, 즉 그 **해**를 말합니다.
    """))

    st.subheader(T("A.1 The cast and the words we use", "A.1 등장인물과 용어"))
    st.markdown(T(
        """
    Every year on the island, three private quantities matter most. There is output, the
    total amount of goods made. There is private consumption, the goods households use up.
    And there is private investment, the goods set aside to build new machines.

    Two inputs make the goods. The first is the stock of private capital, the machines the
    households own. The second is hours worked. Every person has one unit of time each
    year; hours worked are the fraction of that time spent working, and whatever is left
    over is leisure.

    Two prices tie the inputs to their owners. The wage is what a firm pays for one hour of
    work. The rental rate is what a firm pays to use one machine for one year.

    The government's total spending is made of three parts added together. The first is
    public investment, which builds public capital such as roads and bridges. The second
    is in-kind transfer, goods and services the government hands to people directly. The
    third is cash transfer, money paid to people. Public capital is a stock, built up over
    time by public investment.

    Households may value in-kind transfer less than goods they buy for themselves. A number
    between zero and one, which we will call the in-kind value, says how many units of
    their own consumption one unit of in-kind transfer is worth to them. When it is one, a
    meal from the government is as good as a meal they buy; when it is zero, the
    government's gift is worth nothing to them.

    A second number between zero and one, the hand-to-mouth share, tells what fraction of
    the population is hand-to-mouth. The rest, one minus that share, are optimizers.

    The government has four taxes. The labor-tax rate is the fraction of wages it takes
    from optimizers; hand-to-mouth households pay a fraction h of that rate, chosen in
    Control Panel item B2 (half by default), so a fraction below one is a simple progressive
    scheme. The capital-tax rate is the fraction of rental income from machines that the
    government takes. The consumption-tax rate is the fraction added on top of the price
    of everything a household buys. The lump-sum tax is a fixed amount that every
    household, of either kind, pays each year, whatever it earns, works or buys.

    Optimizers care less about the future than the present. The discount factor tells how
    much they value a unit of happiness one year from now compared with the same unit
    today; it equals one divided by one plus the steady-state real interest rate. The
    depreciation rate is the fraction of any stock of capital, private or public, that
    wears out each year.

    Three output elasticities describe the technology. The labor elasticity says by what
    percent output rises when hours rise by one percent. The private-capital elasticity
    does the same for private capital, and it equals one minus the labor elasticity, so
    the two always add up to one. The public-capital elasticity does the same for public
    capital. Finally, the leisure weight says how much households care about leisure
    compared with consumption.

    When we need to tell the two kinds of household apart, we call one "the optimizer" and
    the other "the hand-to-mouth household."
    """,
        """
    섬에서는 매년 세 가지 민간 수량이 가장 중요합니다. 만들어진 재화의 총량인 산출량, 가계가
    써 버리는 재화인 민간소비, 그리고 새 기계를 만들기 위해 떼어 둔 재화인 민간투자입니다.

    재화는 두 가지 투입물로 만듭니다. 첫째는 가계가 소유한 기계, 즉 민간자본의 스톡입니다.
    둘째는 노동시간입니다. 모든 사람은 매년 한 단위의 시간을 가지며, 노동시간은 그중 일하는 데
    쓴 비율이고 나머지는 여가입니다.

    두 가지 가격이 투입물과 그 소유자를 이어 줍니다. 임금은 기업이 한 시간의 노동에 지불하는
    금액입니다. 임대료율은 기업이 기계 한 대를 1년 동안 쓰는 데 지불하는 금액입니다.

    정부의 총지출은 세 부분의 합입니다. 첫째는 도로와 다리 같은 공공자본을 만드는 공공투자입니다.
    둘째는 정부가 사람들에게 직접 건네는 재화와 서비스인 현물이전입니다. 셋째는 사람들에게
    지급하는 돈인 현금이전입니다. 공공자본은 공공투자로 시간이 지나며 쌓이는 스톡입니다.

    가계는 현물이전을 스스로 사는 재화보다 낮게 평가할 수 있습니다. 0과 1 사이의 수인 현물
    가치는 현물이전 한 단위가 가계에게 자신의 소비 몇 단위만큼의 가치가 있는지를 나타냅니다.
    1이면 정부가 준 한 끼는 스스로 산 한 끼만큼 좋고, 0이면 정부의 선물은 가계에게 아무 가치가
    없습니다.

    0과 1 사이의 또 다른 수인 유동성 제약 가계의 비중은 인구 중 유동성 제약 가계의 비율을
    나타냅니다. 나머지, 즉 1에서 그 비중을 뺀 만큼이 최적화 가계입니다.

    정부에게는 네 가지 세금이 있습니다. 노동소득세율은 정부가 최적화 가계의 임금에서 가져가는
    비율이며, 유동성 제약 가계는 그 세율의 h배를 냅니다. h는 제어판의 항목 B2에서 정하며(기본값은
    절반), 1보다 작으면 단순한 누진 구조가 됩니다. 자본소득세율은 정부가 기계의 임대소득에서
    가져가는 비율입니다. 소비세율은 가계가 사는 모든 것의 가격에 더해지는 비율입니다. 정액세는
    어느 종류의 가계든 얼마를 벌고, 일하고, 사든 상관없이 매년 내는 고정된 금액입니다.

    최적화 가계는 현재보다 미래를 덜 중요하게 여깁니다. 할인인자는 1년 뒤 행복 한 단위를 오늘의
    같은 단위에 비해 얼마나 높이 평가하는지를 나타내며, 1을 1 더하기 정상상태 실질이자율로 나눈
    값과 같습니다. 감가상각률은 민간이든 공공이든 자본스톡 중 매년 닳아 없어지는 비율입니다.

    세 가지 산출 탄력성이 기술을 나타냅니다. 노동 탄력성은 노동시간이 1% 늘 때 산출량이 몇 %
    늘어나는지를 말합니다. 민간자본 탄력성은 민간자본에 대해 같은 것을 말하며, 1에서 노동
    탄력성을 뺀 값과 같으므로 둘을 더하면 항상 1입니다. 공공자본 탄력성은 공공자본에 대해 같은
    것을 말합니다. 끝으로 여가 가중치는 가계가 소비에 비해 여가를 얼마나 중요하게 여기는지를
    나타냅니다.

    두 종류의 가계를 구분해야 할 때는 한쪽을 "최적화 가계", 다른 쪽을 "유동성 제약 가계"라고
    부릅니다.
    """))
    with st.container(border=True):
        st.markdown(IN_SYMBOLS)
        st.markdown(T(
            r"""
    | Symbol | Meaning |
    |---|---|
    | $Y_t,\ C_t,\ I_t$ | Output, private consumption, private investment |
    | $K_t,\ N_t$ | Private capital, hours worked (a fraction of the time endowment; $1-N_t$ is leisure) |
    | $w_t,\ R_t$ | Real wage, rental rate of capital |
    | $G_t = I^G_t+G^C_t+G^T_t$ | Government spending: public investment + in-kind transfer + cash transfer |
    | $K^G_t$ | Public capital (built by public investment $I^G_t$) |
    | $\phi$ | How much households value in-kind transfer, relative to their own consumption ($0\le\phi\le1$) |
    | $\lambda$ | Share of households that are hand-to-mouth |
    | $\tau^N_t,\ \tau^K_t,\ \tau^C_t$ | Labor-tax rate (optimizers; hand-to-mouth pay $h\,\tau^N_t$), capital-tax rate (on rental income), consumption-tax rate |
    | $T_t$ | Lump-sum tax, the same amount per household of either type |
    | $\beta=1/(1+r),\ \delta$ | Discount factor ($r$ = steady-state real interest rate), depreciation rate |
    | $\theta_N,\ \theta_K=1-\theta_N,\ \theta_G$ | Output elasticities of labor, private capital, public capital |
    | $\theta_L$ | Weight on leisure in utility |
    | superscript $O$ / $H$ | An optimizing / a hand-to-mouth household |
    """,
            r"""
    | 기호 | 의미 |
    |---|---|
    | $Y_t,\ C_t,\ I_t$ | 산출량, 민간소비, 민간투자 |
    | $K_t,\ N_t$ | 민간자본, 노동시간(시간 부존량 중 비율; $1-N_t$는 여가) |
    | $w_t,\ R_t$ | 실질임금, 자본 임대료율 |
    | $G_t = I^G_t+G^C_t+G^T_t$ | 정부지출: 공공투자 + 현물이전 + 현금이전 |
    | $K^G_t$ | 공공자본(공공투자 $I^G_t$로 축적) |
    | $\phi$ | 가계가 자신의 소비에 비해 현물이전을 평가하는 정도($0\le\phi\le1$) |
    | $\lambda$ | 가계 중 유동성 제약 가계의 비중 |
    | $\tau^N_t,\ \tau^K_t,\ \tau^C_t$ | 노동소득세율(최적화 가계; 유동성 제약 가계는 $h\,\tau^N_t$), 자본소득세율(임대소득에 부과), 소비세율 |
    | $T_t$ | 정액세, 두 유형 모두 가계당 같은 금액 |
    | $\beta=1/(1+r),\ \delta$ | 할인인자($r$ = 정상상태 실질이자율), 감가상각률 |
    | $\theta_N,\ \theta_K=1-\theta_N,\ \theta_G$ | 노동, 민간자본, 공공자본의 산출 탄력성 |
    | $\theta_L$ | 효용에서 여가의 가중치 |
    | 위첨자 $O$ / $H$ | 최적화 가계 / 유동성 제약 가계 |
    """))

    st.subheader(T("A.2 Firms", "A.2 기업"))
    st.markdown(T(
        """
    **What the firms want.** A firm on the island rents machines from their owners and
    hires hours of work, and it chooses how many of each to use so as to make its profit as
    large as possible. Profit is what is left of output after the firm pays the wage for
    every hour it hires and the rental rate for every machine it rents.

    Output is made by a recipe that combines three ingredients. The first is private
    capital: when the firm uses one percent more of it, output rises by a percentage equal
    to the private-capital elasticity. The second is hours: one percent more hours raises
    output by a percentage equal to the labor elasticity. The third is public capital,
    which the government provides and the firm uses for free. Public capital enters the
    recipe not by its raw size but by how large it is compared with a fixed reference
    amount, set at about half of the public capital in the benchmark economy. One percent
    more public capital raises output by a percentage equal to the public-capital
    elasticity. The three effects multiply together. Since the two private elasticities add
    up to one, a firm that doubles both its machines and its hours, while public capital
    stays where it is, exactly doubles its output.

    Because the benchmark economy has about twice the reference amount of public capital,
    the public-capital part of the recipe is larger than one there, and so public capital
    makes firms more productive than they would be at the reference amount. The more
    productive public capital is, that is, the higher the public-capital elasticity, the
    more output the same machines and hours produce. If the public-capital elasticity is
    above zero and public capital fell all the way to nothing, nothing at all could be
    produced; so whenever public capital is productive, the government must keep public
    investment above zero.
    """,
        """
    **기업이 원하는 것.** 섬의 기업은 소유자에게서 기계를 빌리고 노동시간을 고용하며, 이윤이
    가능한 한 커지도록 각각을 얼마나 쓸지 정합니다. 이윤은 산출량에서 고용한 모든 시간에 대한
    임금과 빌린 모든 기계에 대한 임대료를 지불하고 남은 것입니다.

    산출량은 세 가지 재료를 결합하는 조리법으로 만들어집니다. 첫째는 민간자본입니다. 기업이
    민간자본을 1% 더 쓰면 산출량은 민간자본 탄력성만큼의 %로 늘어납니다. 둘째는 노동시간입니다.
    노동시간이 1% 늘면 산출량은 노동 탄력성만큼의 %로 늘어납니다. 셋째는 정부가 제공하고 기업이
    무료로 쓰는 공공자본입니다. 공공자본은 그 크기 자체가 아니라, 기준 경제 공공자본의 약 절반으로
    정한 고정된 기준량에 비해 얼마나 큰지로 조리법에 들어갑니다. 공공자본이 1% 늘면 산출량은
    공공자본 탄력성만큼의 %로 늘어납니다. 세 효과는 서로 곱해집니다. 두 민간 탄력성의 합이 1이므로,
    공공자본은 그대로인 채 기계와 노동시간을 모두 두 배로 늘린 기업은 산출량이 정확히 두 배가
    됩니다.

    기준 경제의 공공자본은 기준량의 약 두 배이므로 조리법의 공공자본 부분이 1보다 크고, 따라서
    공공자본은 기업을 기준량일 때보다 더 생산적으로 만듭니다. 공공자본이 생산적일수록, 즉
    공공자본 탄력성이 높을수록 같은 기계와 노동시간으로 더 많은 산출량을 만듭니다. 공공자본
    탄력성이 0보다 큰데 공공자본이 완전히 사라지면 아무것도 생산할 수 없습니다. 따라서 공공자본이
    생산적일 때 정부는 공공투자를 0보다 크게 유지해야 합니다.
    """))
    with st.container(border=True):
        st.markdown(IN_SYMBOLS)
        st.latex(r"\max_{K_t,\,N_t}\ \ K_t^{\theta_K}\left(\frac{K^G_t}{\bar K^G}\right)^{\theta_G}N_t^{\theta_N} - w_t N_t - R_t K_t")
        st.markdown(T(
            r"The first term is output $Y_t$, with $\theta_K+\theta_N=1$. $\bar K^G$ is a fixed reference amount of public "
            r"capital, about half of the benchmark's, so $K^G/\bar K^G>1$ in the benchmark. "
            r"$\theta_G=\partial\ln Y_t/\partial\ln K^G_t$, and $Y_t=0$ when $K^G_t=0$ and "
            r"$\theta_G>0$, so then $I^G_t>0$ is required.",
            r"첫째 항은 산출량 $Y_t$이며 $\theta_K+\theta_N=1$입니다. $\bar K^G$는 기준 경제 공공자본의 약 "
            r"절반인 고정된 기준량이므로 기준 경제에서 $K^G/\bar K^G>1$입니다. "
            r"$\theta_G=\partial\ln Y_t/\partial\ln K^G_t$이며, $K^G_t=0$이고 $\theta_G>0$이면 $Y_t=0$이므로 "
            r"이때는 $I^G_t>0$이어야 합니다."
        ))
    st.markdown(T(
        """
    **What the firms do.** The firm keeps hiring until the last hour adds exactly as much
    to output as it costs. That last hour's contribution turns out to be the labor
    elasticity times output per hour worked, so the wage equals the labor elasticity times
    output divided by hours. In the same way, the firm keeps renting until the last machine
    adds exactly its rent, so the rental rate equals the private-capital elasticity times
    output divided by the stock of private capital.

    These two rules have a tidy consequence. The wage bill is the labor elasticity's share
    of output, and the rental bill is the private-capital elasticity's share of output.
    Since the two shares add up to one, the wage bill and the rental bill together use up
    all of output, and the firm earns no profit at all. More public capital raises output
    for the same hours and machines, and so it raises both the wage and the rental rate.
    """,
        """
    **기업이 하는 일.** 기업은 마지막 한 시간이 비용만큼 정확히 산출량을 늘릴 때까지 고용합니다.
    마지막 한 시간의 기여는 노동 탄력성 곱하기 시간당 산출량이므로, 임금은 노동 탄력성 곱하기
    산출량 나누기 노동시간과 같습니다. 같은 방식으로 기업은 마지막 기계가 정확히 그 임대료만큼을
    더할 때까지 빌리므로, 임대료율은 민간자본 탄력성 곱하기 산출량 나누기 민간자본 스톡과 같습니다.

    이 두 규칙에서 깔끔한 결과가 나옵니다. 임금 총액은 산출량 중 노동 탄력성의 몫이고, 임대료
    총액은 산출량 중 민간자본 탄력성의 몫입니다. 두 몫의 합이 1이므로 임금 총액과 임대료 총액이
    산출량을 모두 써 버리고, 기업의 이윤은 0입니다. 공공자본이 늘면 같은 노동시간과 기계로 산출량이
    늘어나므로 임금과 임대료율이 모두 오릅니다.
    """))
    with st.container(border=True):
        st.markdown(IN_SYMBOLS)
        st.latex(r"w_t = \theta_N\,\frac{Y_t}{N_t}, \qquad R_t = \theta_K\,\frac{Y_t}{K_t}")
        st.latex(r"\Longrightarrow\quad w_tN_t + R_tK_t = (\theta_N+\theta_K)\,Y_t = Y_t")

    st.subheader(T("A.3 Optimizing households (share 1 − λ)", "A.3 최적화 가계 (비중 1 − λ)"))
    st.markdown(T(
        """
    **What the optimizers want.** The optimizers make up the share of the population that
    is not hand-to-mouth. They own every machine on the island, so every unit of rent goes
    to them. Each year they choose how much to consume, how many hours to work, and how
    much to invest, and they do so to make the happiness of their whole, never-ending
    future as large as possible.

    Their happiness in any one year has two parts. The first part comes from what we may
    call effective consumption: the goods they buy for themselves, plus in-kind transfer
    counted at its in-kind value, so that one unit of in-kind transfer counts as that many
    units of their own goods. Happiness grows with the logarithm of effective consumption,
    which means that each one-percent rise in effective consumption adds the same amount of
    happiness, whether they are rich or poor. The second part comes from leisure: the
    logarithm of leisure, multiplied by the leisure weight. To value their whole future,
    the optimizers add up the happiness of every year from now on, but they shrink next
    year's happiness by the discount factor, the year after that by the discount factor
    twice over, and so on forever.

    Each year the optimizers face a budget. What they spend goes to two uses: consumption,
    where every unit costs one plus the consumption-tax rate, and investment in new
    machines. What they have to spend is their labor income, the wage times their hours,
    plus their capital income, the rental rate times their machines; the government takes
    the labor-tax rate's fraction of their labor income and the capital-tax rate's fraction
    of their capital income, and also the lump-sum tax. Spending must equal what is left. They receive no cash transfer, unless the
    hand-to-mouth share is zero: in that case the optimizers are the whole population, cash
    transfer is paid to them and added to what they have to spend, and the island becomes
    a single representative household.

    Their machines also change from year to year. Next year's stock of machines equals
    this year's stock, minus the depreciation rate's fraction that wears out, plus this
    year's investment.
    """,
        """
    **최적화 가계가 원하는 것.** 최적화 가계는 인구 중 유동성 제약 가계가 아닌 부분입니다. 이들은
    섬의 모든 기계를 소유하므로 임대료는 모두 이들에게 돌아갑니다. 이들은 매년 얼마나 소비하고,
    몇 시간 일하고, 얼마나 투자할지를 정하며, 끝없이 이어지는 미래 전체의 행복이 가능한 한
    커지도록 그렇게 합니다.

    어느 한 해의 행복은 두 부분으로 이루어집니다. 첫째는 실효 소비라고 부를 수 있는 것에서
    나옵니다. 스스로 사는 재화에, 현물이전 한 단위를 그만큼의 자기 재화로 치도록 현물 가치로 센
    현물이전을 더한 것입니다. 행복은 실효 소비의 로그에 따라 늘어나므로, 부자든 가난하든 실효
    소비가 1% 늘 때마다 같은 양의 행복이 더해집니다. 둘째는 여가에서 나옵니다. 여가의 로그에 여가
    가중치를 곱한 것입니다. 미래 전체를 평가하기 위해 최적화 가계는 지금부터 모든 해의 행복을
    더하되, 다음 해의 행복은 할인인자만큼, 그다음 해는 할인인자를 두 번 곱한 만큼 줄이는 식으로
    영원히 계속합니다.

    최적화 가계는 매년 예산에 직면합니다. 지출은 두 가지 용도로 쓰입니다. 한 단위에 1 더하기
    소비세율이 드는 소비와, 새 기계에 대한 투자입니다. 쓸 수 있는 돈은 임금 곱하기 노동시간인
    노동소득과 임대료율 곱하기 기계인 자본소득이며, 정부는 노동소득의 노동소득세율만큼과 자본소득의
    자본소득세율만큼, 그리고 정액세를 가져갑니다. 지출은 남은 금액과 같아야 합니다. 이들은 현금이전을 받지
    않습니다. 다만 유동성 제약 가계의 비중이 0이면 최적화 가계가 인구 전체이므로 현금이전이 이들에게
    지급되어 쓸 수 있는 돈에 더해지고, 섬은 하나의 대표 가계가 됩니다.

    이들의 기계도 해마다 변합니다. 다음 해의 기계 스톡은 올해의 스톡에서 감가상각률만큼 닳은 것을
    빼고 올해의 투자를 더한 것과 같습니다.
    """))
    with st.container(border=True):
        st.markdown(IN_SYMBOLS)
        st.latex(r"\max\ \sum_{t=0}^{\infty} \beta^t \Big[\ln\big(C^O_t + \phi\,G^C_t\big) + \theta_L \ln\big(1-N^O_t\big)\Big]")
        st.markdown(SUBJECT_TO)
        st.latex(r"(1+\tau^C_t)\,C^O_t + I^O_t = (1-\tau^N_t)\,w_t N^O_t + (1-\tau^K_t)\,R_t K^O_t - T_t")
        st.latex(r"K^O_{t+1} = (1-\delta)\,K^O_t + I^O_t")
        st.markdown(T(r"When $\lambda=0$, the term $+\,G^T_t$ is added to the right-hand side of the budget.",
                      r"$\lambda=0$이면 예산제약식의 우변에 $+\,G^T_t$ 항이 더해집니다."))
    st.markdown(T(
        """
    **What the optimizers do.** Two rules describe their best choices.

    The first rule balances work against leisure. Take the leisure weight, multiply it by
    effective consumption, and divide by leisure. That is what one more hour of leisure is
    worth, measured in goods. It must equal what one more hour of work brings in goods: the
    wage, reduced by the labor-tax fraction, and then divided by one plus the
    consumption-tax rate, since every good bought carries that tax. If an hour of leisure
    were worth more than this, they would work less; if it were worth less, they would work
    more.

    The second rule, the Euler equation, balances today against tomorrow. Giving up one
    unit of goods today means giving up one divided by one plus today's consumption-tax
    rate units of consumption, and each of those units is worth one divided by today's
    effective consumption in happiness. That unit of goods, invested instead, becomes a
    machine that next year earns the rental rate, of which the government keeps next
    year's capital-tax fraction; the machine itself is still there, except for the
    depreciation-rate fraction that wore out. So the unit returns one, plus the after-tax
    rental rate, minus the depreciation rate. Those goods buy consumption at next year's
    price, one plus next year's consumption-tax rate, and each unit of consumption is worth
    one divided by next year's effective consumption. Finally the whole of next year's gain
    is shrunk by the discount factor. At the best plan, the happiness lost today equals the
    discounted happiness gained tomorrow exactly.

    These two rules show how each tax bends behavior. The labor tax appears only in the
    first rule: it shrinks the reward for an hour of work, and so it discourages work. The
    capital tax appears only in the Euler equation: it shrinks the reward for saving, and
    so it discourages building machines. The consumption tax lowers how many goods an hour
    of work can buy, so it discourages work much as the labor tax does. But when its rate
    is the same today and tomorrow, it raises the price of consumption equally in both
    years and cancels out of the Euler equation, so it does not discourage saving.
    """,
        """
    **최적화 가계가 하는 일.** 두 가지 규칙이 최선의 선택을 나타냅니다.

    첫째 규칙은 노동과 여가의 균형을 잡습니다. 여가 가중치에 실효 소비를 곱하고 여가로 나누세요.
    이것이 재화로 잰 여가 한 시간의 가치입니다. 이 값은 한 시간 더 일해서 얻는 재화와 같아야
    합니다. 즉 임금에서 노동소득세만큼을 줄이고, 사는 모든 재화에 소비세가 붙으므로 1 더하기
    소비세율로 나눈 값입니다. 여가 한 시간이 이보다 가치 있다면 덜 일하고, 덜 가치 있다면 더
    일할 것입니다.

    둘째 규칙인 오일러 방정식은 오늘과 내일의 균형을 잡습니다. 오늘 재화 한 단위를 포기하면 1을
    1 더하기 오늘의 소비세율로 나눈 만큼의 소비를 포기하는 것이고, 그 소비 한 단위는 행복으로 1
    나누기 오늘의 실효 소비만큼의 가치가 있습니다. 그 재화 한 단위를 대신 투자하면 기계가 되어
    다음 해에 임대료율만큼을 벌고, 정부는 그중 다음 해의 자본소득세율만큼을 가져갑니다. 기계
    자체는 감가상각률만큼 닳은 것을 빼고 그대로 남습니다. 따라서 그 한 단위는 1 더하기 세후
    임대료율 빼기 감가상각률을 돌려줍니다. 이 재화로 다음 해의 가격, 즉 1 더하기 다음 해의
    소비세율로 소비를 사고, 그 소비 한 단위는 1 나누기 다음 해의 실효 소비만큼의 가치가 있습니다.
    끝으로 다음 해의 이득 전체를 할인인자만큼 줄입니다. 최선의 계획에서는 오늘 잃는 행복이 할인된
    내일의 행복 증가와 정확히 같습니다.

    이 두 규칙은 각 세금이 행동을 어떻게 바꾸는지 보여 줍니다. 노동소득세는 첫째 규칙에만
    나타납니다. 노동 한 시간의 보상을 줄여 노동 의욕을 꺾습니다. 자본소득세는 오일러 방정식에만
    나타납니다. 저축의 보상을 줄여 기계를 만드는 것을 꺼리게 합니다. 소비세는 노동 한 시간으로 살
    수 있는 재화를 줄이므로 노동소득세처럼 노동 의욕을 꺾습니다. 그러나 오늘과 내일의 세율이
    같으면 두 해의 소비 가격을 똑같이 올려 오일러 방정식에서 상쇄되므로 저축 의욕은 꺾지 않습니다.
    """))
    with st.container(border=True):
        st.markdown(IN_SYMBOLS)
        st.markdown(T(
            r"**Step 1. Lagrangian.** Replace $I^O_t$ with $K^O_{t+1}-(1-\delta)K^O_t$ from the "
            r"law of motion, and attach a multiplier $\mu_t$ to each year's budget. $\mu_t$ is the "
            r"happiness that one more unit of goods brings in year $t$.",
            r"**1단계. 라그랑지안.** 운동법칙을 이용해 $I^O_t$를 $K^O_{t+1}-(1-\delta)K^O_t$로 바꾸고, "
            r"매년의 예산에 승수 $\mu_t$를 붙입니다. $\mu_t$는 $t$년에 재화 한 단위가 더 가져다주는 "
            r"행복입니다."
        ))
        st.latex(
            r"\begin{aligned}\mathcal{L} = \sum_{t=0}^{\infty} \beta^t \Big\{ "
            r"&\ln\big(C^O_t+\phi\,G^C_t\big) + \theta_L \ln\big(1-N^O_t\big) \\ "
            r"&+ \mu_t\Big[(1-\tau^N_t)\,w_t N^O_t + (1-\tau^K_t)\,R_t K^O_t "
            r"- T_t - (1+\tau^C_t)\,C^O_t - K^O_{t+1} + (1-\delta)K^O_t\Big] \Big\}\end{aligned}"
        )
        st.markdown(FOC)
        st.latex(r"\partial C^O_t:\quad \frac{1}{C^O_t+\phi\,G^C_t} = \mu_t\,(1+\tau^C_t)")
        st.latex(r"\partial N^O_t:\quad \frac{\theta_L}{1-N^O_t} = \mu_t\,(1-\tau^N_t)\,w_t")
        st.latex(r"\partial K^O_{t+1}:\quad \mu_t = \beta\,\mu_{t+1}\big[1+(1-\tau^K_{t+1})\,R_{t+1}-\delta\big]")
        st.markdown(T(
            r"$K^O_{t+1}$ appears twice: in year $t$'s budget, where buying it costs $\mu_t$, and "
            r"in year $t+1$'s budget, where it pays $(1-\tau^K_{t+1})R_{t+1}+(1-\delta)$, "
            r"discounted by $\beta$.",
            r"$K^O_{t+1}$는 두 번 나타납니다. $t$년의 예산에서는 이를 사는 데 $\mu_t$가 들고, $t+1$년의 "
            r"예산에서는 $\beta$로 할인된 $(1-\tau^K_{t+1})R_{t+1}+(1-\delta)$를 돌려줍니다."
        ))
        st.markdown(T(r"**Step 3. Labor-leisure.** Divide the $\partial N^O_t$ condition by the $\partial C^O_t$ condition; $\mu_t$ cancels.",
                      r"**3단계. 노동-여가.** $\partial N^O_t$ 조건을 $\partial C^O_t$ 조건으로 나누면 $\mu_t$가 상쇄됩니다."))
        st.latex(r"\underbrace{\theta_L\,\frac{C^O_t+\phi\,G^C_t}{1-N^O_t}}_{" + LEISURE_VALUE
                 + r"} = \underbrace{\frac{(1-\tau^N_t)\,w_t}{1+\tau^C_t}}_{" + WORK_BUYS + r"}")
        st.markdown(T(
            r"**Step 4. Euler equation.** The $\partial C^O_t$ condition gives "
            r"$\mu_t = 1/\big[(1+\tau^C_t)(C^O_t+\phi\,G^C_t)\big]$, and the same for $t+1$. "
            r"Substitute both into the $\partial K^O_{t+1}$ condition.",
            r"**4단계. 오일러 방정식.** $\partial C^O_t$ 조건에서 "
            r"$\mu_t = 1/\big[(1+\tau^C_t)(C^O_t+\phi\,G^C_t)\big]$이고, $t+1$에서도 마찬가지입니다. "
            r"둘을 $\partial K^O_{t+1}$ 조건에 대입합니다."
        ))
        st.latex(r"\underbrace{\frac{1}{(1+\tau^C_t)(C^O_t+\phi\,G^C_t)}}_{"
                 + T(r"\text{happiness lost by giving up a unit of goods today}",
                     r"\text{오늘 재화 한 단위를 포기해서 잃는 행복}")
                 + r"} = \underbrace{\beta\,\frac{1+(1-\tau^K_{t+1})\,R_{t+1}-\delta}{(1+\tau^C_{t+1})(C^O_{t+1}+\phi\,G^C_{t+1})}}_{"
                 + T(r"\text{discounted happiness gained by investing it}", r"\text{그것을 투자해서 얻는 할인된 행복}")
                 + r"}")
        st.markdown(T(
            r"$\tau^N$ enters only the first condition and $\tau^K$ only the second; $\tau^C$ "
            r"enters the first and cancels from the second when $\tau^C_t=\tau^C_{t+1}$.",
            r"$\tau^N$는 첫째 조건에만, $\tau^K$는 둘째 조건에만 들어갑니다. $\tau^C$는 첫째 조건에 "
            r"들어가며, $\tau^C_t=\tau^C_{t+1}$이면 둘째 조건에서 상쇄됩니다."
        ))

    st.subheader(T("A.4 Hand-to-mouth households (share λ)", "A.4 유동성 제약 가계 (비중 λ)"))
    st.markdown(T(
        """
    **What the hand-to-mouth households want.** The hand-to-mouth households own no
    machines and can neither save nor borrow, so whatever they receive this year they spend
    this year. Their happiness has the same two parts as the optimizers': the logarithm of
    effective consumption, their own goods plus in-kind transfer counted at its in-kind
    value, and the leisure weight times the logarithm of leisure. Each year they choose how
    much to consume and how many hours to work to make that year's happiness as large as
    possible.

    Their budget is simple. What they spend on consumption, at one plus the consumption-tax
    rate per unit, equals their wage times their hours, less the labor tax at the fraction
    h of the optimizers' rate, plus their share of the cash transfer, less the lump-sum tax.
    All of the island's cash
    transfer goes to them, so each hand-to-mouth household receives total cash transfer
    divided by the hand-to-mouth share. They own no machines, so they pay no capital tax,
    but every good they buy carries the consumption tax, and they pay the same lump-sum
    tax as everyone else. Nothing
    they do this year changes what they can do next year, so they solve their problem one
    year at a time.
    """,
        """
    **유동성 제약 가계가 원하는 것.** 유동성 제약 가계는 기계가 없고 저축도 차입도 할 수 없으므로
    올해 받은 것은 올해 모두 씁니다. 이들의 행복은 최적화 가계와 같은 두 부분으로 이루어집니다.
    자기 재화에 현물 가치로 센 현물이전을 더한 실효 소비의 로그, 그리고 여가 가중치 곱하기 여가의
    로그입니다. 이들은 매년 그해의 행복이 가능한 한 커지도록 얼마나 소비하고 몇 시간 일할지
    정합니다.

    이들의 예산은 단순합니다. 한 단위에 1 더하기 소비세율이 드는 소비 지출은 임금 곱하기
    노동시간에서 최적화 가계 세율의 h배인 노동소득세를 빼고, 현금이전 중 자기 몫을 더하고, 정액세를
    뺀 것과 같습니다. 섬의 현금이전은 모두 이들에게 가므로, 유동성 제약 가계 하나는 총현금이전을 유동성
    제약 가계의 비중으로 나눈 만큼을 받습니다. 기계가 없으므로 자본소득세는 내지 않지만, 사는
    모든 재화에는 소비세가 붙고, 다른 모든 가계와 같은 정액세를 냅니다. 올해 하는 일이 내년에 할 수 있는 일을 바꾸지 않으므로, 이들은
    한 해씩 문제를 풉니다.
    """))
    with st.container(border=True):
        st.markdown(IN_SYMBOLS)
        st.latex(r"\max_{C^H_t,\,N^H_t}\ \ln\big(C^H_t + \phi\,G^C_t\big) + \theta_L \ln\big(1-N^H_t\big)")
        st.markdown(SUBJECT_TO)
        st.latex(r"(1+\tau^C_t)\,C^H_t = \big(1-h\,\tau^N_t\big)\,w_t N^H_t + \frac{G^T_t}{\lambda} - T_t")
    st.markdown(T(
        """
    **What the hand-to-mouth households do.** They follow the same work-versus-leisure rule
    as the optimizers, with one change: the labor tax takes only the fraction h of the
    optimizers' rate. The leisure weight times their effective consumption, divided by their leisure,
    must equal their after-tax wage divided by one plus the consumption-tax rate.

    Putting this rule together with their budget tells us their hours directly. First add
    up their resources other than work: the cash transfer each one receives, less the
    lump-sum tax, plus the
    in-kind transfer counted at its in-kind value and priced as if it were bought at the
    after-tax price, that is, multiplied by one plus the consumption-tax rate. Multiply
    these other resources by the leisure weight and subtract the result from the after-tax
    wage. Then divide by the after-tax wage times one plus the leisure weight. What comes
    out is
    the fraction of their time they work. If it comes out below zero, they do not work at
    all, and their hours are zero.

    The rule says that the richer they are without working, the less they work. More cash
    transfer or more in-kind transfer means fewer hours; a higher after-tax wage or a
    higher lump-sum tax means more.
    Once their hours are known, their consumption follows from their budget.
    """,
        """
    **유동성 제약 가계가 하는 일.** 이들은 최적화 가계와 같은 노동-여가 규칙을 따르되, 한 가지가
    다릅니다. 노동소득세가 최적화 가계 세율의 h배만 가져갑니다. 여가 가중치 곱하기 실효 소비를
    여가로 나눈 값이 세후 임금을 1 더하기 소비세율로 나눈 값과 같아야 합니다.

    이 규칙을 예산과 합치면 노동시간이 바로 나옵니다. 먼저 노동 외의 자원을 더합니다. 각자가 받는
    현금이전에서 정액세를 빼고, 현물 가치로 세고 세후 가격으로 산 것처럼 1 더하기 소비세율을 곱한 현물이전을
    더합니다. 이 노동 외 자원에 여가 가중치를 곱해 세후 임금에서 뺍니다. 그런 다음 세후 임금 곱하기
    1 더하기 여가 가중치로 나눕니다. 그 결과가 시간 중 일하는 비율입니다. 결과가 0보다 작으면 전혀
    일하지 않으며 노동시간은 0입니다.

    이 규칙은 일하지 않고도 부유할수록 덜 일한다는 것을 말해 줍니다. 현금이전이나 현물이전이
    많을수록 노동시간이 줄고, 세후 임금이나 정액세가 높을수록 늘어납니다. 노동시간을 알면 소비는 예산에서
    나옵니다.
    """))
    with st.container(border=True):
        st.markdown(IN_SYMBOLS)
        st.markdown(T(
            r"**Step 1. Lagrangian.** Nothing links one year to the next, so the problem is "
            r"solved one year at a time. Attach a multiplier $\mu_t$ to this year's budget; "
            r"$\mu_t$ is the happiness that one more unit of goods brings this year.",
            r"**1단계. 라그랑지안.** 한 해와 다음 해를 잇는 것이 없으므로 문제를 한 해씩 풉니다. "
            r"올해의 예산에 승수 $\mu_t$를 붙입니다. $\mu_t$는 올해 재화 한 단위가 더 가져다주는 "
            r"행복입니다."
        ))
        st.latex(
            r"\mathcal{L} = \ln\big(C^H_t+\phi\,G^C_t\big) + \theta_L \ln\big(1-N^H_t\big) "
            r"+ \mu_t\Big[\big(1-h\,\tau^N_t\big)\,w_t N^H_t + \frac{G^T_t}{\lambda} - T_t - (1+\tau^C_t)\,C^H_t\Big]"
        )
        st.markdown(FOC)
        st.latex(r"\partial C^H_t:\quad \frac{1}{C^H_t+\phi\,G^C_t} = \mu_t\,(1+\tau^C_t)")
        st.latex(r"\partial N^H_t:\quad \frac{\theta_L}{1-N^H_t} = \mu_t\,\big(1-h\,\tau^N_t\big)\,w_t")
        st.markdown(T(
            r"Compare the optimizers' $\partial N^O_t$ condition: $w_t$ here is multiplied by "
            r"$(1-h\,\tau^N_t)$ instead of $(1-\tau^N_t)$, because the hand-to-mouth households' "
            r"wages are taxed at the fraction $h$ of the rate. Write $w^H_t=(1-h\,\tau^N_t)\,w_t$ for their "
            r"after-tax wage.",
            r"최적화 가계의 $\partial N^O_t$ 조건과 비교해 보세요. 여기서 $w_t$에는 $(1-\tau^N_t)$ 대신 "
            r"$(1-h\,\tau^N_t)$가 곱해집니다. 유동성 제약 가계의 임금에는 세율의 $h$배가 부과되기 "
            r"때문입니다. 이들의 세후 임금을 $w^H_t=(1-h\,\tau^N_t)\,w_t$로 씁니다."
        ))
        st.markdown(T(
            r"**Step 3. Labor-leisure (when $N^H_t>0$).** Divide the $\partial N^H_t$ condition "
            r"by the $\partial C^H_t$ condition; $\mu_t$ cancels.",
            r"**3단계. 노동-여가($N^H_t>0$일 때).** $\partial N^H_t$ 조건을 $\partial C^H_t$ 조건으로 "
            r"나누면 $\mu_t$가 상쇄됩니다."
        ))
        st.latex(r"\underbrace{\theta_L\,\frac{C^H_t+\phi\,G^C_t}{1-N^H_t}}_{" + LEISURE_VALUE
                 + r"} = \underbrace{\frac{w^H_t}{1+\tau^C_t}}_{" + WORK_BUYS + r"}")
        st.markdown(T(
            r"This is the optimizers' rule with $w^H_t$ in place of $(1-\tau^N_t)w_t$. If even the first hour "
            r"of work is worth less than leisure, $\theta_L\,(C^H_t+\phi\,G^C_t) \ge w^H_t/(1+\tau^C_t)$ "
            r"at $N^H_t=0$, they do not work: $N^H_t=0$.",
            r"이는 $(1-\tau^N_t)w_t$ 자리에 $w^H_t$가 들어간 최적화 가계의 규칙입니다. 첫 한 시간의 "
            r"노동조차 여가보다 가치가 낮으면, 즉 $N^H_t=0$에서 "
            r"$\theta_L\,(C^H_t+\phi\,G^C_t) \ge w^H_t/(1+\tau^C_t)$이면 일하지 않습니다: $N^H_t=0$."
        ))
        st.markdown(T(r"**Step 4. No Euler equation.**", r"**4단계. 오일러 방정식 없음.**"))
        st.markdown(T(
            r"The Euler equation links today's consumption to tomorrow's through saving. "
            r"Hand-to-mouth households cannot save or borrow, so they have no such link "
            r"and no Euler equation. Their budget takes its place and fixes consumption each "
            r"year. So $R_{t+1}$, $\tau^K_{t+1}$ and future policy do not enter their choices; "
            r"only this year's $w_t$, $\tau^N_t$, $\tau^C_t$, $T_t$, $G^T_t$ and $G^C_t$ do.",
            r"오일러 방정식은 저축을 통해 오늘의 소비와 내일의 소비를 잇습니다. 유동성 제약 가계는 "
            r"저축도 차입도 할 수 없으므로 그런 연결이 없고 오일러 방정식도 없습니다. 그 자리를 예산이 "
            r"대신하여 매년의 소비를 정합니다. 따라서 $R_{t+1}$, $\tau^K_{t+1}$, 미래의 정책은 이들의 "
            r"선택에 들어가지 않으며, 올해의 $w_t$, $\tau^N_t$, $\tau^C_t$, $T_t$, $G^T_t$, $G^C_t$만 들어갑니다."
        ))
        st.latex(r"(1+\tau^C_t)\,C^H_t = w^H_t N^H_t + \frac{G^T_t}{\lambda} - T_t")
        st.markdown(T(
            r"**Step 5. Hours and consumption.** Substitute $C^H_t$ from the budget into the "
            r"labor-leisure rule, multiply both sides by $(1+\tau^C_t)(1-N^H_t)$, and solve "
            r"for $N^H_t$:",
            r"**5단계. 노동시간과 소비.** 예산에서 구한 $C^H_t$를 노동-여가 규칙에 대입하고, 양변에 "
            r"$(1+\tau^C_t)(1-N^H_t)$를 곱해 $N^H_t$에 대해 풉니다:"
        ))
        st.latex(r"N^H_t = \max\Bigg\{0,\ \frac{w^H_t - \theta_L\left(\dfrac{G^T_t}{\lambda} - T_t + (1+\tau^C_t)\,\phi\,G^C_t\right)}{(1+\theta_L)\,w^H_t}\Bigg\}")
        st.latex(r"C^H_t = \frac{w^H_t N^H_t + G^T_t/\lambda - T_t}{1+\tau^C_t}")

    st.subheader(T("A.5 Government", "A.5 정부"))
    st.markdown(T(
        """
    **What the government does.** The government sets its total spending as a share of
    output (Control Panel item A1) and divides it into its three parts (item A2); item C changes
    that share, permanently or for a few years. Its total spending each year is exactly
    public investment plus in-kind transfer plus cash transfer.

    Public investment builds public capital the same way private investment builds
    machines. Next year's public capital equals this year's public capital, minus the
    depreciation-rate fraction that wears out, plus this year's public investment.
    """,
        """
    **정부가 하는 일.** 정부는 총지출을 산출량 대비 비중으로 정하고(제어판 항목 A1) 세 부분으로
    나눕니다(항목 A2). 항목 C는 그 비중을 영구적으로 또는 몇 년 동안 바꿉니다. 매년의 총지출은
    정확히 공공투자, 현물이전, 현금이전의 합입니다.

    공공투자는 민간투자가 기계를 만드는 것과 같은 방식으로 공공자본을 만듭니다. 다음 해의
    공공자본은 올해의 공공자본에서 감가상각률만큼 닳은 것을 빼고 올해의 공공투자를 더한 것과
    같습니다.
    """))
    with st.container(border=True):
        st.markdown(IN_SYMBOLS)
        st.latex(r"G_t = I^G_t + G^C_t + G^T_t, \qquad K^G_{t+1} = (1-\delta)\,K^G_t + I^G_t")
    st.markdown(T(
        """
    **How the government pays.** The government cannot borrow, so every year the four
    taxes together must pay for all of its spending. Control Panel item B1 fixes the share of
    spending that each tax pays for, in the order labor, capital, consumption, lump-sum,
    and the four shares add up to one. The tax rates then adjust each year so that each tax raises
    exactly its share. Item B2 sets h, the hand-to-mouth households' labor-tax rate as a
    fraction of the optimizers'.

    The labor tax falls on everyone's wages, at the full rate for optimizers and the
    fraction h of the rate for hand-to-mouth households. The rate times the optimizers'
    wage bill, plus h times the rate times the hand-to-mouth households' wage bill, must
    equal the labor-tax share times total spending. The lower h is, the higher the
    optimizers' rate must be to raise the same revenue.

    The capital tax falls on rental income, and only the optimizers own machines. The
    capital-tax rate times the island's total rental income, the rental rate times all the
    machines, must equal the capital-tax share times total spending. Since the firms pay
    the private-capital elasticity's share of output as rent, the capital-tax rate is the
    capital-tax share of spending divided by that share of output.

    Both kinds of household pay the consumption tax. The consumption-tax rate times the
    island's total private consumption must equal the consumption-tax share times total
    spending.

    Every household pays the same lump-sum tax. The population adds up to one, so the
    lump-sum tax per household equals the lump-sum share times total spending. It does
    not depend on anything a household chooses, so it changes no one's reward for working
    or saving.
    """,
        """
    **정부가 조달하는 방법.** 정부는 차입할 수 없으므로 매년 네 가지 세금이 함께 모든 지출을
    감당해야 합니다. 제어판 항목 B1은 각 세금이 감당하는 지출의 비중을 노동, 자본, 소비, 정액의
    순서로 정하며, 네 비중의 합은 1입니다. 그러면 세율이 매년 조정되어 각 세금이 정확히 자기 몫을
    거둡니다. 항목 B2는 최적화 가계 세율 대비 유동성 제약 가계의 노동소득세율인 h를 정합니다.

    노동소득세는 모든 가계의 임금에 부과되며, 최적화 가계는 전체 세율을, 유동성 제약 가계는 세율의
    h배를 냅니다. 세율 곱하기 최적화 가계의 임금 총액에 h 곱하기 세율 곱하기 유동성 제약 가계의 임금
    총액을 더한 값은 노동소득세의 비중 곱하기 총지출과 같아야 합니다. h가 낮을수록 같은 세수를
    거두기 위해 최적화 가계의 세율이 높아야 합니다.

    자본소득세는 임대소득에 부과되며, 기계는 최적화 가계만 소유합니다. 자본소득세율 곱하기 섬
    전체의 임대소득, 즉 임대료율 곱하기 모든 기계는 자본소득세의 비중 곱하기 총지출과 같아야
    합니다. 기업은 산출량 중 민간자본 탄력성의 몫을 임대료로 지불하므로, 자본소득세율은 지출 중
    자본소득세의 비중을 산출량 중 그 몫으로 나눈 값입니다.

    두 종류의 가계 모두 소비세를 냅니다. 소비세율 곱하기 섬 전체의 민간소비는 소비세의 비중 곱하기
    총지출과 같아야 합니다.

    모든 가계는 같은 정액세를 냅니다. 인구의 합이 1이므로 가계당 정액세는 정액세의 비중 곱하기
    총지출과 같습니다. 정액세는 가계가 선택하는 어떤 것에도 의존하지 않으므로, 누구의 노동이나
    저축의 보상도 바꾸지 않습니다.
    """))
    with st.container(border=True):
        st.markdown(IN_SYMBOLS)
        st.markdown(T(r"With $f^N+f^K+f^C+f^L=1$ (item B1) and $0\le h\le1$ (item B2):",
                      r"$f^N+f^K+f^C+f^L=1$(항목 B1), $0\le h\le1$(항목 B2)일 때:"))
        st.latex(r"\tau^N_t\,(1-\lambda)\,w_t N^O_t + h\,\tau^N_t\,\lambda\,w_t N^H_t = f^N G_t")
        st.latex(r"\tau^K_t\,R_t K_t = f^K G_t \quad\Longleftrightarrow\quad \tau^K_t = \frac{f^K G_t}{\theta_K Y_t}, \qquad \tau^C_t\,C_t = f^C G_t")
        st.latex(r"T_t = f^L G_t")

    st.subheader(T("A.6 Market clearing and equilibrium", "A.6 시장청산과 균형"))
    st.markdown(T(
        """
    **Adding up the households.** The island's totals come from weighting each kind of
    household by its share of the population. Total private consumption is the
    hand-to-mouth share times what each hand-to-mouth household consumes, plus the
    optimizers' share times what each optimizer consumes. Total hours are built the same
    way from the two kinds' hours. Since only optimizers own machines, the island's private
    capital is the optimizers' share times each optimizer's machines, and the island's
    private investment is the optimizers' share times each optimizer's investment.
    """,
        """
    **가계를 합산하기.** 섬 전체의 총량은 각 종류의 가계를 인구 중 비중으로 가중하여 구합니다.
    총민간소비는 유동성 제약 가계의 비중 곱하기 유동성 제약 가계 하나의 소비에, 최적화 가계의 비중
    곱하기 최적화 가계 하나의 소비를 더한 것입니다. 총노동시간도 두 종류의 노동시간으로 같은 방식으로
    구합니다. 기계는 최적화 가계만 소유하므로, 섬의 민간자본은 최적화 가계의 비중 곱하기 최적화 가계
    하나의 기계이고, 섬의 민간투자는 최적화 가계의 비중 곱하기 최적화 가계 하나의 투자입니다.
    """))
    with st.container(border=True):
        st.markdown(IN_SYMBOLS)
        st.latex(r"C_t = \lambda\,C^H_t + (1-\lambda)\,C^O_t, \qquad N_t = \lambda\,N^H_t + (1-\lambda)\,N^O_t")
        st.latex(r"K_t = (1-\lambda)\,K^O_t, \qquad I_t = (1-\lambda)\,I^O_t")
    st.markdown(T(
        """
    **The goods market.** When we add together the two households' budgets and the
    government's budget, the taxes paid by one side cancel the taxes received by the other,
    and the wages and rents cancel the firm's costs. What remains is a statement about
    goods: everything the island makes each year is used in exactly four ways. Output
    equals private consumption, plus private investment, plus public investment, plus
    in-kind transfer.

    Cash transfer is absent from this list. It does not use up any goods; it only moves
    income from taxpayers to the people who receive it, and they then spend it, so it
    already shows up inside private consumption.
    """,
        """
    **재화시장.** 두 가계의 예산과 정부의 예산을 더하면, 한쪽이 내는 세금은 다른 쪽이 받는 세금과
    상쇄되고, 임금과 임대료는 기업의 비용과 상쇄됩니다. 남는 것은 재화에 관한 명제입니다. 섬이
    매년 만드는 모든 것은 정확히 네 가지로 쓰입니다. 산출량은 민간소비, 민간투자, 공공투자,
    현물이전의 합과 같습니다.

    현금이전은 이 목록에 없습니다. 현금이전은 재화를 전혀 쓰지 않고 납세자에게서 받는 사람에게
    소득을 옮길 뿐이며, 받은 사람이 그것을 쓰므로 이미 민간소비 안에 나타납니다.
    """))
    with st.container(border=True):
        st.markdown(IN_SYMBOLS)
        st.latex(r"Y_t = C_t + I_t + I^G_t + G^C_t \qquad (G^T_t "
                 + T(r"\text{ does not appear}", r"\text{는 나타나지 않음}") + r")")
    st.markdown(T(
        """
    **Equilibrium.** An equilibrium is a path through time of the wage, the rental rate,
    and every quantity, along which the firms follow their two hiring rules, the optimizers
    follow their two rules and their budget, the hand-to-mouth households follow their rule
    and their budget, the government follows its spending and tax rules, and the markets
    for labor, for capital, and for goods all clear in every year.
    """,
        """
    **균형.** 균형은 임금, 임대료율, 모든 수량의 시간 경로로서, 그 경로를 따라 기업은 두 가지 고용
    규칙을, 최적화 가계는 두 가지 규칙과 예산을, 유동성 제약 가계는 자신의 규칙과 예산을, 정부는
    지출과 조세 규칙을 따르고, 노동시장, 자본시장, 재화시장이 매년 모두 청산되는 것입니다.
    """))
    with st.container(border=True):
        st.markdown(IN_SYMBOLS)
        st.markdown(T(
            r"An equilibrium is a sequence $\{w_t, R_t, C^O_t, C^H_t, N^O_t, N^H_t, I^O_t, "
            r"K^O_{t+1}, K^G_{t+1}, \tau^N_t, \tau^K_t, \tau^C_t\}_{t\ge0}$ satisfying the "
            r"conditions of A.2–A.5, the aggregation identities, and the goods-market "
            r"condition, for every $t$.",
            r"균형은 모든 $t$에 대해 A.2~A.5의 조건, 합산 항등식, 재화시장 조건을 만족하는 수열 "
            r"$\{w_t, R_t, C^O_t, C^H_t, N^O_t, N^H_t, I^O_t, "
            r"K^O_{t+1}, K^G_{t+1}, \tau^N_t, \tau^K_t, \tau^C_t\}_{t\ge0}$입니다."
        ))

    st.subheader(T("A.7 Steady state and transition", "A.7 정상상태와 이행"))
    st.markdown(T(
        """
    **The steady state.** Suppose the island has settled down so that nothing changes from
    one year to the next. Then today's and tomorrow's effective consumption are the same,
    the tax rates are the same, and the Euler equation becomes very simple: the rental
    rate, after the capital tax has taken its fraction, must equal the real interest rate
    plus the depreciation rate. In words, the after-tax return on a machine must be just
    enough to pay the interest on the funds tied up in it and to replace the part that
    wears out.

    This rule fixes the rental rate, and through the firms' rental rule it fixes how many
    machines are used per hour of work. A higher capital-tax rate means the before-tax
    rental rate must be higher to leave the same after-tax return, and a higher rental rate
    means fewer machines per worker. The labor and consumption taxes do not appear in this
    rule at all.

    Public capital also settles down. It stops changing when public investment just
    replaces what wears out, so in the long run public capital equals public investment
    divided by the depreciation rate.

    With the rental rate and the machines per hour known, the two work-versus-leisure rules
    and the households' budgets determine how many hours each kind of household works and
    how much each consumes. The leisure weight is chosen so that, before the policy
    changes, total hours worked are one fifth, twenty percent, of everyone's time.
    """,
        """
    **정상상태.** 섬이 자리를 잡아 해마다 아무것도 변하지 않는다고 해 봅시다. 그러면 오늘과 내일의
    실효 소비가 같고 세율도 같으므로, 오일러 방정식이 아주 단순해집니다. 자본소득세가 자기 몫을
    가져간 뒤의 임대료율이 실질이자율과 감가상각률의 합과 같아야 합니다. 말로 하면, 기계의 세후
    수익률은 기계에 묶인 자금의 이자를 내고 닳은 부분을 대체하기에 딱 충분해야 합니다.

    이 규칙이 임대료율을 정하고, 기업의 임대 규칙을 통해 노동 한 시간당 쓰이는 기계의 수를
    정합니다. 자본소득세율이 높으면 같은 세후 수익률을 남기기 위해 세전 임대료율이 높아야 하고,
    임대료율이 높으면 근로자 한 명당 기계가 줄어듭니다. 노동소득세와 소비세는 이 규칙에 전혀
    나타나지 않습니다.

    공공자본도 자리를 잡습니다. 공공투자가 닳는 부분을 딱 대체할 때 공공자본은 변하지 않으므로,
    장기에 공공자본은 공공투자를 감가상각률로 나눈 값과 같습니다.

    임대료율과 시간당 기계의 수를 알면, 두 가지 노동-여가 규칙과 가계의 예산이 각 종류의 가계가 몇
    시간 일하고 얼마나 소비하는지를 정합니다. 여가 가중치는 정책이 바뀌기 전 총노동시간이 모든
    사람의 시간 중 5분의 1, 즉 20%가 되도록 정합니다.
    """))
    with st.container(border=True):
        st.markdown(IN_SYMBOLS)
        st.markdown(T(r"With all variables constant and $\beta=1/(1+r)$, the Euler equation becomes",
                      r"모든 변수가 일정하고 $\beta=1/(1+r)$이면 오일러 방정식은 다음과 같습니다."))
        st.latex(r"(1-\tau^K)\,R = r + \delta")
        st.markdown(T(r"With $R=\theta_K Y/K$ and the production function, this fixes the capital-labor ratio:",
                      r"$R=\theta_K Y/K$와 생산함수를 이용하면 자본-노동 비율이 정해집니다:"))
        st.latex(r"\frac{K}{N} = \left[\frac{\theta_K\,(K^G/\bar K^G)^{\theta_G}}{R}\right]^{1/\theta_N}")
        st.latex(r"K^G = \frac{I^G}{\delta}")
        st.markdown(T(r"and $\theta_L$ is set so that $N = 0.20$ before the policy change.",
                      r"그리고 $\theta_L$은 정책 변화 이전에 $N = 0.20$이 되도록 정합니다."))
    st.markdown(T(
        """
    **The transition.** When the government changes its policy, the island does not jump
    straight to its new steady state. Machines and public capital can change only slowly,
    year by year, through investment. Consumption, hours, the wage, and the rental rate, on
    the other hand, can jump at once. The app finds the one path along which every rule in
    this story holds in every single year and the island converges to its new steady
    state. That path is what the transition charts in Section S2 show.
    """,
        """
    **이행.** 정부가 정책을 바꾸어도 섬은 곧바로 새 정상상태로 뛰어가지 않습니다. 기계와 공공자본은
    투자를 통해 해마다 천천히만 변할 수 있습니다. 반면 소비, 노동시간, 임금, 임대료율은 즉시 뛸 수
    있습니다. 앱은 이 이야기의 모든 규칙이 매년 빠짐없이 성립하고 섬이 새 정상상태로 수렴하는
    단 하나의 경로를 찾습니다. S2의 이행경로 그래프가 보여 주는 것이 그 경로입니다.
    """))
    with st.container(border=True):
        st.markdown(IN_SYMBOLS)
        st.markdown(T(
            r"$K_0$ and $K^G_0$ are given by the old steady state; $C_t$, $N_t$, $w_t$, $R_t$ "
            r"may jump at $t=0$. The transition path satisfies every condition of A.2–A.6 for "
            r"all $t\ge0$ and converges to the new steady state as $t\to\infty$.",
            r"$K_0$와 $K^G_0$는 기존 정상상태에서 주어지며, $C_t$, $N_t$, $w_t$, $R_t$는 $t=0$에서 뛸 수 "
            r"있습니다. 이행경로는 모든 $t\ge0$에 대해 A.2~A.6의 모든 조건을 만족하고, $t\to\infty$일 때 "
            r"새 정상상태로 수렴합니다."
        ))
    st.markdown(T(
        """
    **Special case.** Strip the island down. Make the hand-to-mouth share zero, so that
    everyone is an optimizer. Use only one of the four taxes. And
    spend all government money on things households do not value: in-kind transfer with an
    in-kind value of zero, or public investment with a public-capital elasticity of zero.
    What is left is the standard neoclassical growth model with government spending.
    """,
        """
    **특수한 경우.** 섬을 단순하게 만들어 봅시다. 유동성 제약 가계의 비중을 0으로 하여 모두가
    최적화 가계가 되게 합니다. 네 가지 세금 중 하나만 씁니다. 그리고 정부의 돈을 모두 가계가
    가치를 두지 않는 곳, 즉 현물 가치가 0인 현물이전이나 공공자본 탄력성이 0인 공공투자에 씁니다.
    남는 것은 정부지출이 있는 표준적인 신고전파 성장모형입니다.
    """))
    with st.container(border=True):
        st.markdown(IN_SYMBOLS)
        st.markdown(T(
            r"Special case: $\lambda=0$; $f^N=1$, $f^K=1$, $f^C=1$ or $f^L=1$; spending on $G^C$ "
            r"with $\phi=0$, or on $I^G$ with $\theta_G=0$.",
            r"특수한 경우: $\lambda=0$; $f^N=1$, $f^K=1$, $f^C=1$ 또는 $f^L=1$; $\phi=0$인 $G^C$ 또는 "
            r"$\theta_G=0$인 $I^G$에 대한 지출."
        ))
    st.markdown(T(
        """
    **One result to explore.** Suppose there is no labor tax, so the government uses only
    the capital and consumption taxes (a labor share of zero in item B1). Then shifting cash transfer toward the hand-to-mouth
    households changes *who* does the island's work, but not *total* long-run output, as
    long as the hand-to-mouth households still work some hours. The reason is that, with
    logarithmic happiness, the two kinds of household's work-versus-leisure rules add up to
    a single rule for the whole island, and a transfer from one kind to the other does not
    change that combined rule. The capital tax does not upset this, since it does not enter
    the work-versus-leisure rules. The result also holds with a labor tax if both kinds of
    household pay the same rate (h = 100% in item B2). But once hand-to-mouth households pay a
    different rate (h below 100%), the two rules no longer face the same after-tax wage,
    they no longer add up to one rule, and the result no longer holds.
    """,
        """
    **탐구해 볼 결과 하나.** 노동소득세가 없어서 정부가 자본소득세와 소비세만 쓴다고 해 봅시다
    (항목 B1에서 노동의 비중 0). 그러면 유동성 제약 가계가 여전히 얼마간 일하는 한, 현금이전을
    유동성 제약 가계 쪽으로 옮기면 섬의 일을 *누가* 하는지는 바뀌지만 장기 산출량의 *총량*은 바뀌지
    않습니다. 로그 형태의 행복에서는 두 종류의 가계의 노동-여가 규칙을 더하면 섬 전체에 대한 하나의
    규칙이 되고, 한 종류에서 다른 종류로의 이전은 그 합쳐진 규칙을 바꾸지 않기 때문입니다.
    자본소득세는 노동-여가 규칙에 들어가지 않으므로 이를 흔들지 않습니다. 두 종류의 가계가 같은
    세율을 내면(항목 B2에서 h = 100%) 노동소득세가 있어도 이 결과가 성립합니다. 그러나 유동성 제약
    가계가 다른 세율을 내면(h가 100% 미만) 두 규칙은 더 이상 같은 세후 임금에 직면하지 않고, 하나의
    규칙으로 합쳐지지 않으며, 이 결과는 더 이상 성립하지 않습니다.
    """))
    with st.container(border=True):
        st.markdown(IN_SYMBOLS)
        st.markdown(T(r"If $\tau^N=0$ or $h=1$, and $N^H>0$, both types $i=O,H$ satisfy",
                      r"$\tau^N=0$ 또는 $h=1$이고 $N^H>0$이면, 두 유형 $i=O,H$ 모두 다음을 만족합니다."))
        st.latex(r"\theta_L\,(C^i+\phi G^C) = \frac{(1-\tau^N)\,w}{1+\tau^C}\,(1-N^i)")
        st.markdown(T(r"Weighting by $1-\lambda$ and $\lambda$ and adding gives one aggregate condition,",
                      r"$1-\lambda$와 $\lambda$로 가중하여 더하면 하나의 총량 조건이 됩니다."))
        st.latex(r"\theta_L\,(C+\phi G^C) = \frac{(1-\tau^N)\,w}{1+\tau^C}\,(1-N)")
        st.markdown(T(
            r"which does not depend on how income is split between the types. With "
            r"$\tau^N>0$ and $h<1$ the optimizers face $(1-\tau^N)w$ and the hand-to-mouth "
            r"households $(1-h\,\tau^N)w$, and the conditions no longer aggregate.",
            r"이 조건은 소득이 두 유형 사이에 어떻게 나뉘는지에 의존하지 않습니다. $\tau^N>0$이고 "
            r"$h<1$이면 최적화 가계는 $(1-\tau^N)w$에, 유동성 제약 가계는 $(1-h\,\tau^N)w$에 직면하므로 "
            r"조건이 더 이상 합산되지 않습니다."
        ))
