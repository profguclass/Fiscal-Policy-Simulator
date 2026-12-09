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

    Picture an island whose population adds up to exactly one. On it live five kinds of
    agents. There are **firms**, which make goods. There are **high-income households**,
    who look ahead, own most of the island's private machines, and decide how much to
    save for the future. There are **middle-income households**, who own a fixed share of
    the machines, like a pension or fund account, but cannot save or borrow on their own,
    and spend each year's income in that same year. There are **low-income households**, who are
    just as unable to save, work in a separate and lower-paid labor market, and receive
    most of the government's cash transfer. And there is a **government**, which spends,
    builds, and taxes.

    Each of these agents faces its own problem. It wants to do the best it can, but it is
    held back by some constraint. The story of this island is the story of a set of prices
    and quantities at which every agent has solved its own problem at the same moment, and
    at which every market, for each kind of labor, for the use of capital, and for goods,
    balances exactly. Economists call that state of affairs an **equilibrium**. In each
    section below, we first tell what an agent wants and what holds it back, which is its
    **problem**, and then what its best choice must look like, which is its **solution**.
    """,
        """
    모형의 각 부분은 먼저 말로만 된 이야기로 설명합니다. 이어지는 **기호로 나타내면** 상자는
    같은 부분을 공식적인 방정식으로 보여 줍니다.

    인구를 모두 더하면 정확히 1이 되는 섬을 떠올려 보세요. 이 섬에는 다섯 종류의 경제주체가
    삽니다. 재화를 만드는 **기업**이 있습니다. 앞을 내다보고, 섬의 민간 기계 대부분을
    소유하며, 미래를 위해 얼마나 저축할지 정하는 **고소득 가계**가 있습니다. 연금이나 펀드 계좌처럼
    기계의 고정된 지분을 소유하지만 스스로 저축도 차입도 할 수 없어 매년의 소득을 그해에 모두 쓰는
    **중간소득 가계**가 있습니다. 마찬가지로 저축할 수 없고,
    분리된 저임금 노동시장에서 일하며, 정부의 현금이전 대부분을 받는 **저소득 가계**가 있습니다.
    그리고 지출하고, 건설하고, 세금을 거두는 **정부**가 있습니다.

    각 경제주체는 저마다의 문제에 직면합니다. 할 수 있는 한 최선을 다하고 싶지만 어떤 제약에
    묶여 있습니다. 이 섬의 이야기는 모든 경제주체가 같은 순간에 자신의 문제를 풀고, 각 종류의
    노동시장, 자본 사용 시장, 재화시장의 모든 시장이 정확히 균형을 이루는 가격과 수량의
    이야기입니다. 경제학자들은 이런 상태를 **균형**이라고 부릅니다. 아래 각 절에서는 먼저
    경제주체가 무엇을 원하고 무엇이 그것을 가로막는지, 즉 그 **문제**를 말하고, 이어서 최선의
    선택이 어떤 모습이어야 하는지, 즉 그 **해**를 말합니다.
    """))

    st.subheader(T("A.1 The cast and the words we use", "A.1 등장인물과 용어"))
    st.markdown(T(
        """
    Every year on the island, three private quantities matter most. There is output, the
    total amount of goods made. There is private consumption, the goods households use up.
    And there is private investment, the goods set aside to build new machines.

    Three inputs make the goods. The first is the stock of private capital, the machines
    the high- and middle-income households own. The second and third are hours of work in two separate
    labor markets. Every person has one unit of time each year; hours worked are the
    fraction of that time spent working, and whatever is left over is leisure. High- and
    middle-income households work in the **primary** labor market, where they are two
    different skill types; low-income households work in the **secondary** labor market.

    Prices tie the inputs to their owners. Each type of household has its own wage, what a
    firm pays for one hour of that type's work. The rental rate is what a firm pays to use
    one machine for one year.

    The government's total spending is made of three parts added together. The first is
    public investment, which builds public capital such as roads and bridges. The second
    is in-kind transfer, goods and services the government hands to everyone directly. The
    third is cash transfer, money paid to low-income households and, by a share chosen in
    Control Panel item A3 (30% by default), to middle-income households. Public capital is a
    stock, built up over time by public investment.

    Households may value in-kind transfer less than goods they buy for themselves. A number
    between zero and one, which we will call the in-kind value, says how many units of
    their own consumption one unit of in-kind transfer is worth to them. When it is one, a
    meal from the government is as good as a meal they buy; when it is zero, the
    government's gift is worth nothing to them.

    Three population shares, adding up to one, tell what fraction of the island is high,
    middle and low income.

    The government has four taxes. The labor-tax rate is the fraction of wages it takes
    from high-income households; middle-income households pay a fraction h of that rate,
    chosen in Control Panel item B2 (half by default), and low-income households a
    fraction hᴸ, chosen in item B3 (a quarter by default). Think of the labor tax as
    income tax plus social contributions, which nearly every worker pays. The capital-tax rate is the fraction of rental income from machines
    that the government takes. The consumption-tax rate is the fraction added on top of
    the price of everything a household buys. The lump-sum tax is a fixed amount that
    every household, of any kind, pays each year, whatever it earns, works or buys.

    High-income households care less about the future than the present. The discount
    factor tells how much they value a unit of happiness one year from now compared with
    the same unit today; it equals one divided by one plus the steady-state real interest
    rate. The depreciation rate is the fraction of any stock of capital, private or public,
    that wears out each year.

    Output elasticities describe the technology: by what percent output rises when one
    input rises by one percent. There is one for private capital, one for each of the two
    labor markets, and one for public capital. The first three add up to one. Two further
    numbers describe the primary labor market: the elasticity of substitution between the
    two skill types, which says how easily firms can replace one with the other, and the
    skill weight, which says how productive high-income work is there. Finally, the
    leisure weight says how much households care about leisure compared with consumption.
    """,
        """
    섬에서는 매년 세 가지 민간 수량이 가장 중요합니다. 만들어진 재화의 총량인 산출량, 가계가
    써 버리는 재화인 민간소비, 그리고 새 기계를 만들기 위해 떼어 둔 재화인 민간투자입니다.

    재화는 세 가지 투입물로 만듭니다. 첫째는 고소득과 중간소득 가계가 소유한 기계, 즉
    민간자본의 스톡입니다. 둘째와 셋째는 분리된 두 노동시장의 노동시간입니다. 모든 사람은 매년 한 단위의
    시간을 가지며, 노동시간은 그중 일하는 데 쓴 비율이고 나머지는 여가입니다. 고소득과 중간소득
    가계는 **1차** 노동시장에서 서로 다른 두 숙련 유형으로 일하고, 저소득 가계는 **2차**
    노동시장에서 일합니다.

    가격이 투입물과 그 소유자를 이어 줍니다. 가계 유형마다 고유한 임금, 즉 기업이 그 유형의
    노동 한 시간에 지불하는 금액이 있습니다. 임대료율은 기업이 기계 한 대를 1년 동안 쓰는 데
    지불하는 금액입니다.

    정부의 총지출은 세 부분의 합입니다. 첫째는 도로와 다리 같은 공공자본을 만드는 공공투자입니다.
    둘째는 정부가 모든 사람에게 직접 건네는 재화와 서비스인 현물이전입니다. 셋째는 저소득 가계에,
    그리고 제어판 항목 A3에서 정하는 비중(기본값 30%)만큼 중간소득 가계에 지급하는 돈인
    현금이전입니다. 공공자본은 공공투자로 시간이 지나며 쌓이는 스톡입니다.

    가계는 현물이전을 스스로 사는 재화보다 낮게 평가할 수 있습니다. 0과 1 사이의 수인 현물
    가치는 현물이전 한 단위가 가계에게 자신의 소비 몇 단위만큼의 가치가 있는지를 나타냅니다.
    1이면 정부가 준 한 끼는 스스로 산 한 끼만큼 좋고, 0이면 정부의 선물은 가계에게 아무 가치가
    없습니다.

    합이 1인 세 인구 비중은 섬의 몇 %가 고소득, 중간소득, 저소득인지를 나타냅니다.

    정부에게는 네 가지 세금이 있습니다. 노동소득세율은 정부가 고소득 가계의 임금에서 가져가는
    비율이며, 중간소득 가계는 그 세율의 h배를 내고(h는 제어판 항목 B2에서 정하며 기본값은 절반),
    저소득 가계는 hᴸ배를 냅니다(hᴸ는 항목 B3에서 정하며 기본값은 4분의 1). 노동소득세는 거의 모든
    근로자가 내는 소득세와 사회보험료를 합친 것으로 보면 됩니다. 자본소득세율은 정부가 기계의 임대소득에서
    가져가는 비율입니다. 소비세율은 가계가 사는 모든 것의 가격에 더해지는 비율입니다. 정액세는
    어느 종류의 가계든 얼마를 벌고, 일하고, 사든 상관없이 매년 내는 고정된 금액입니다.

    고소득 가계는 현재보다 미래를 덜 중요하게 여깁니다. 할인인자는 1년 뒤 행복 한 단위를 오늘의
    같은 단위에 비해 얼마나 높이 평가하는지를 나타내며, 1을 1 더하기 정상상태 실질이자율로 나눈
    값과 같습니다. 감가상각률은 민간이든 공공이든 자본스톡 중 매년 닳아 없어지는 비율입니다.

    산출 탄력성이 기술을 나타냅니다. 한 투입물이 1% 늘 때 산출량이 몇 % 늘어나는지입니다.
    민간자본, 두 노동시장 각각, 공공자본에 대해 하나씩 있으며, 앞의 셋을 더하면 1입니다. 1차
    노동시장은 두 수가 더 나타냅니다. 기업이 한 숙련 유형을 다른 유형으로 얼마나 쉽게 대체할 수
    있는지를 말하는 두 숙련 유형 사이의 대체탄력성, 그리고 그 시장에서 고소득 가계의 노동이 얼마나
    생산적인지를 말하는 숙련 가중치입니다. 끝으로 여가 가중치는 가계가 소비에 비해 여가를 얼마나
    중요하게 여기는지를 나타냅니다.
    """))
    with st.container(border=True):
        st.markdown(IN_SYMBOLS)
        st.markdown(T(
            r"""
    | Symbol | Meaning |
    |---|---|
    | $Y_t,\ C_t,\ I_t$ | Output, private consumption, private investment |
    | superscript $i=H,M,L$ | A high-, middle- or low-income household |
    | $\lambda^H+\lambda^M+\lambda^L=1$ | Population shares of the three types |
    | $k$ | Share of private capital owned by middle-income households (item E3); high-income households own $1-k$ |
    | $g$ | Share of the cash transfer paid to middle-income households (item A3); low-income households get $1-g$ |
    | $K_t,\ N^i_t$ | Private capital, hours worked by a type-$i$ household (a fraction of the time endowment; $1-N^i_t$ is leisure) |
    | $N_{1t},\ N_{2t}$ | Labor in the primary market (types $H$ and $M$) and the secondary market (type $L$) |
    | $w^i_t,\ R_t$ | Real wage of type $i$, rental rate of capital |
    | $G_t = I^G_t+G^C_t+G^T_t$ | Government spending: public investment + in-kind transfer + cash transfer |
    | $K^G_t$ | Public capital (built by public investment $I^G_t$) |
    | $\phi$ | How much households value in-kind transfer, relative to their own consumption ($0\le\phi\le1$) |
    | $\tau^N_t,\ \tau^K_t,\ \tau^C_t$ | Labor-tax rate (type $H$; type $M$ pays $h\,\tau^N_t$, type $L$ pays $h^L\tau^N_t$), capital-tax rate (on rental income), consumption-tax rate |
    | $T_t$ | Lump-sum tax, the same amount per household of every type |
    | $\beta=1/(1+r),\ \delta$ | Discount factor ($r$ = steady-state real interest rate), depreciation rate |
    | $\theta_K,\ \theta_1,\ \theta_2,\ \theta_G$ | Output elasticities of private capital, primary and secondary labor ($\theta_K+\theta_1+\theta_2=1$; labor share $\theta_N=\theta_1+\theta_2$), public capital |
    | $\sigma,\ \alpha$ | Elasticity of substitution between types $H$ and $M$, skill weight of type $H$ |
    | $\theta_L$ | Weight on leisure in utility |
    """,
            r"""
    | 기호 | 의미 |
    |---|---|
    | $Y_t,\ C_t,\ I_t$ | 산출량, 민간소비, 민간투자 |
    | 위첨자 $i=H,M,L$ | 고소득, 중간소득, 저소득 가계 |
    | $\lambda^H+\lambda^M+\lambda^L=1$ | 세 유형의 인구 비중 |
    | $k$ | 민간자본 중 중간소득 가계의 지분(항목 E3); 고소득 가계는 $1-k$를 소유 |
    | $g$ | 현금이전 중 중간소득 가계에 지급되는 비중(항목 A3); 저소득 가계는 $1-g$를 받음 |
    | $K_t,\ N^i_t$ | 민간자본, 유형 $i$ 가계의 노동시간(시간 부존량 중 비율; $1-N^i_t$는 여가) |
    | $N_{1t},\ N_{2t}$ | 1차 노동시장(유형 $H$와 $M$)과 2차 노동시장(유형 $L$)의 노동 |
    | $w^i_t,\ R_t$ | 유형 $i$의 실질임금, 자본 임대료율 |
    | $G_t = I^G_t+G^C_t+G^T_t$ | 정부지출: 공공투자 + 현물이전 + 현금이전 |
    | $K^G_t$ | 공공자본(공공투자 $I^G_t$로 축적) |
    | $\phi$ | 가계가 자신의 소비에 비해 현물이전을 평가하는 정도($0\le\phi\le1$) |
    | $\tau^N_t,\ \tau^K_t,\ \tau^C_t$ | 노동소득세율(유형 $H$; 유형 $M$은 $h\,\tau^N_t$, 유형 $L$은 $h^L\tau^N_t$), 자본소득세율(임대소득에 부과), 소비세율 |
    | $T_t$ | 정액세, 모든 유형의 가계당 같은 금액 |
    | $\beta=1/(1+r),\ \delta$ | 할인인자($r$ = 정상상태 실질이자율), 감가상각률 |
    | $\theta_K,\ \theta_1,\ \theta_2,\ \theta_G$ | 민간자본, 1차와 2차 노동, 공공자본의 산출 탄력성($\theta_K+\theta_1+\theta_2=1$; 노동소득분배율 $\theta_N=\theta_1+\theta_2$) |
    | $\sigma,\ \alpha$ | 유형 $H$와 $M$ 사이의 대체탄력성, 유형 $H$의 숙련 가중치 |
    | $\theta_L$ | 효용에서 여가의 가중치 |
    """))

    st.subheader(T("A.2 Firms", "A.2 기업"))
    st.markdown(T(
        """
    **What the firms want.** A firm on the island rents machines from their owners and
    hires hours of each type of work, and it chooses how much of each to use so as to make
    its profit as large as possible. Profit is what is left of output after the firm pays
    each wage for every hour it hires and the rental rate for every machine it rents.

    Output is made by a recipe that combines four ingredients, each raising output by its
    own elasticity: private capital, primary-market labor, secondary-market labor, and
    public capital, which the government provides and the firm uses for free. The three
    effects multiply together. Public capital enters not by its raw size but by how large
    it is compared with a fixed reference amount, set at about half of the public capital
    in the benchmark economy. Since the elasticities of private capital and the two kinds
    of labor add up to one, a firm that doubles its machines and all its hours, while
    public capital stays where it is, exactly doubles its output. A scale number in front,
    total factor productivity, only sets the units, so that the benchmark economy's output
    is ₩3,000 trillion.

    Primary-market labor is itself a blend of high- and middle-income hours. The blend
    allows the two skill types to replace each other, but not perfectly: the elasticity of
    substitution says by what percent the ratio of their hours rises when their relative
    wage falls by one percent. The skill weight sets how much high-income hours count in
    the blend. Doubling both types' hours doubles the blend.

    If the public-capital elasticity is above zero and public capital fell all the way to
    nothing, nothing at all could be produced; so whenever public capital is productive,
    the government must keep public investment above zero.
    """,
        """
    **기업이 원하는 것.** 섬의 기업은 소유자에게서 기계를 빌리고 각 유형의 노동시간을 고용하며,
    이윤이 가능한 한 커지도록 각각을 얼마나 쓸지 정합니다. 이윤은 산출량에서 고용한 모든 시간에
    대한 각 임금과 빌린 모든 기계에 대한 임대료를 지불하고 남은 것입니다.

    산출량은 네 가지 재료를 결합하는 조리법으로 만들어지며, 각 재료는 자기 탄력성만큼 산출량을
    늘립니다. 민간자본, 1차 노동시장의 노동, 2차 노동시장의 노동, 그리고 정부가 제공하고 기업이
    무료로 쓰는 공공자본입니다. 효과들은 서로 곱해집니다. 공공자본은 그 크기 자체가 아니라, 기준
    경제 공공자본의 약 절반으로 정한 고정된 기준량에 비해 얼마나 큰지로 들어갑니다. 민간자본과 두
    종류의 노동의 탄력성을 더하면 1이므로, 공공자본은 그대로인 채 기계와 모든 노동시간을 두 배로
    늘린 기업은 산출량이 정확히 두 배가 됩니다. 앞에 붙는 규모 상수인 총요소생산성은 단위만
    정하며, 기준 경제의 산출량이 3,000조 원이 되게 합니다.

    1차 노동시장의 노동은 그 자체가 고소득과 중간소득 가계의 노동시간을 섞은 것입니다. 이 혼합은
    두 숙련 유형이 서로를 대체할 수 있게 하지만 완전하지는 않습니다. 대체탄력성은 상대임금이 1%
    내릴 때 두 유형의 노동시간 비율이 몇 % 오르는지를 말합니다. 숙련 가중치는 혼합에서 고소득
    가계의 노동시간이 얼마나 크게 세어지는지를 정합니다. 두 유형의 노동시간을 모두 두 배로 하면
    혼합도 두 배가 됩니다.

    공공자본 탄력성이 0보다 큰데 공공자본이 완전히 사라지면 아무것도 생산할 수 없습니다. 따라서
    공공자본이 생산적일 때 정부는 공공투자를 0보다 크게 유지해야 합니다.
    """))
    with st.container(border=True):
        st.markdown(IN_SYMBOLS)
        st.latex(r"\max\ \ \bar A\,K_t^{\theta_K}\left(\frac{K^G_t}{\bar K^G}\right)^{\theta_G}N_{1t}^{\theta_1}N_{2t}^{\theta_2}"
                 r" - w^H_t E^H_t - w^M_t E^M_t - w^L_t N_{2t} - R_t K_t")
        st.latex(r"N_{1t} = \Big[\alpha\,(E^H_t)^{\rho} + (1-\alpha)\,(E^M_t)^{\rho}\Big]^{1/\rho},"
                 r"\qquad \rho=\frac{\sigma-1}{\sigma}")
        st.latex(r"E^H_t=\lambda^H N^H_t,\qquad E^M_t=\lambda^M N^M_t,\qquad N_{2t}=\lambda^L N^L_t")
        st.markdown(T(
            r"The first term is output $Y_t$, with $\theta_K+\theta_1+\theta_2=1$; $\sigma=1.4$. "
            r"$\bar K^G$ is a fixed reference amount of public capital, about half of the "
            r"benchmark's, so $K^G/\bar K^G>1$ in the benchmark. $Y_t=0$ when $K^G_t=0$ and "
            r"$\theta_G>0$, so then $I^G_t>0$ is required.",
            r"첫째 항은 산출량 $Y_t$이며 $\theta_K+\theta_1+\theta_2=1$, $\sigma=1.4$입니다. "
            r"$\bar K^G$는 기준 경제 공공자본의 약 절반인 고정된 기준량이므로 기준 경제에서 "
            r"$K^G/\bar K^G>1$입니다. $K^G_t=0$이고 $\theta_G>0$이면 $Y_t=0$이므로 이때는 $I^G_t>0$이어야 "
            r"합니다."
        ))
    st.markdown(T(
        """
    **What the firms do.** The firm keeps hiring each type until the last hour adds exactly
    as much to output as it costs, so each wage equals that type's marginal product. In the
    secondary market this is simply the secondary-labor elasticity times output per
    secondary-market hour. In the primary market it is the primary-labor elasticity times
    output per unit of the blend, times how much one more hour of the type adds to the
    blend. The more hours a type supplies relative to the other, the less its last hour
    adds, so the skill premium, the high-income wage over the middle-income wage, falls
    when high-income households work more relative to middle-income ones. In the same way
    the rental rate equals the private-capital elasticity times output divided by the
    stock of private capital.

    These rules have a tidy consequence. The primary-market wage bill is the
    primary-labor elasticity's share of output, the secondary-market wage bill the
    secondary-labor elasticity's share, and the rental bill the private-capital
    elasticity's share. The three shares add up to one, so wages and rent use up all of
    output and the firm earns no profit at all.
    """,
        """
    **기업이 하는 일.** 기업은 각 유형의 마지막 한 시간이 비용만큼 정확히 산출량을 늘릴 때까지
    고용하므로, 각 임금은 그 유형의 한계생산과 같습니다. 2차 노동시장에서는 단순히 2차 노동
    탄력성 곱하기 2차 노동시장 한 시간당 산출량입니다. 1차 노동시장에서는 1차 노동 탄력성 곱하기
    혼합 한 단위당 산출량에, 그 유형의 한 시간이 혼합을 얼마나 늘리는지를 곱한 것입니다. 한
    유형이 다른 유형에 비해 많이 일할수록 마지막 한 시간의 기여는 작아지므로, 고소득 가계가
    중간소득 가계에 비해 더 많이 일하면 숙련 프리미엄, 즉 고소득 임금 대 중간소득 임금의 비율이
    내려갑니다. 같은 방식으로 임대료율은 민간자본 탄력성 곱하기 산출량 나누기 민간자본 스톡과
    같습니다.

    이 규칙들에서 깔끔한 결과가 나옵니다. 1차 노동시장의 임금 총액은 산출량 중 1차 노동 탄력성의
    몫, 2차 노동시장의 임금 총액은 2차 노동 탄력성의 몫, 임대료 총액은 민간자본 탄력성의
    몫입니다. 세 몫의 합이 1이므로 임금과 임대료가 산출량을 모두 써 버리고, 기업의 이윤은
    0입니다.
    """))
    with st.container(border=True):
        st.markdown(IN_SYMBOLS)
        st.latex(r"w^H_t = \theta_1\frac{Y_t}{N_{1t}}\,\alpha\left(\frac{N_{1t}}{E^H_t}\right)^{1/\sigma},\qquad "
                 r"w^M_t = \theta_1\frac{Y_t}{N_{1t}}\,(1-\alpha)\left(\frac{N_{1t}}{E^M_t}\right)^{1/\sigma}")
        st.latex(r"w^L_t = \theta_2\,\frac{Y_t}{N_{2t}}, \qquad R_t = \theta_K\,\frac{Y_t}{K_t}, \qquad "
                 r"\frac{w^H_t}{w^M_t} = \frac{\alpha}{1-\alpha}\left(\frac{E^M_t}{E^H_t}\right)^{1/\sigma}")
        st.latex(r"\Longrightarrow\quad \underbrace{w^H_tE^H_t + w^M_tE^M_t}_{\theta_1 Y_t} + "
                 r"\underbrace{w^L_tN_{2t}}_{\theta_2 Y_t} + \underbrace{R_tK_t}_{\theta_K Y_t} = Y_t")

    st.subheader(T("A.3 High-income households (share λᴴ)", "A.3 고소득 가계 (비중 λᴴ)"))
    st.markdown(T(
        """
    **What high-income households want.** They own the share of the island's machines
    that middle-income households do not, and they decide how much the island invests:
    middle-income households' machines grow in step with theirs, so that the two always
    own the same shares. Each year they choose how much to consume, how many hours
    to work, and how much to invest, and they do so to make the happiness of their whole,
    never-ending future as large as possible.

    Their happiness in any one year has two parts. The first part comes from what we may
    call effective consumption: the goods they buy for themselves, plus in-kind transfer
    counted at its in-kind value. Happiness grows with the logarithm of effective
    consumption, which means that each one-percent rise in effective consumption adds the
    same amount of happiness, whether they are rich or poor. The second part comes from
    leisure: the logarithm of leisure, multiplied by the leisure weight. To value their
    whole future, they add up the happiness of every year from now on, but they shrink
    next year's happiness by the discount factor, the year after that by the discount
    factor twice over, and so on forever.

    Each year they face a budget. What they spend goes to two uses: consumption, where
    every unit costs one plus the consumption-tax rate, and investment in new machines.
    What they have to spend is their labor income, their wage times their hours, plus their
    capital income, the rental rate times their machines; the government takes the
    labor-tax rate's fraction of their labor income and the capital-tax rate's fraction of
    their capital income, and also the lump-sum tax. They receive no cash transfer.

    Their machines also change from year to year. Next year's stock of machines equals
    this year's stock, minus the depreciation rate's fraction that wears out, plus this
    year's investment.
    """,
        """
    **고소득 가계가 원하는 것.** 이들은 섬의 기계 중 중간소득 가계가 소유하지 않은 지분을
    소유하며, 섬이 얼마나 투자할지 정합니다. 중간소득 가계의 기계는 이들의 기계와 같은 비율로
    늘어나므로 두 지분은 항상 같습니다. 이들은 매년 얼마나 소비하고, 몇 시간 일하고, 얼마나 투자할지를 정하며, 끝없이
    이어지는 미래 전체의 행복이 가능한 한 커지도록 그렇게 합니다.

    어느 한 해의 행복은 두 부분으로 이루어집니다. 첫째는 실효 소비라고 부를 수 있는 것에서
    나옵니다. 스스로 사는 재화에 현물 가치로 센 현물이전을 더한 것입니다. 행복은 실효 소비의
    로그에 따라 늘어나므로, 부자든 가난하든 실효 소비가 1% 늘 때마다 같은 양의 행복이 더해집니다.
    둘째는 여가에서 나옵니다. 여가의 로그에 여가 가중치를 곱한 것입니다. 미래 전체를 평가하기 위해
    이들은 지금부터 모든 해의 행복을 더하되, 다음 해의 행복은 할인인자만큼, 그다음 해는 할인인자를
    두 번 곱한 만큼 줄이는 식으로 영원히 계속합니다.

    이들은 매년 예산에 직면합니다. 지출은 두 가지 용도로 쓰입니다. 한 단위에 1 더하기 소비세율이
    드는 소비와, 새 기계에 대한 투자입니다. 쓸 수 있는 돈은 자신의 임금 곱하기 노동시간인
    노동소득과 임대료율 곱하기 기계인 자본소득이며, 정부는 노동소득의 노동소득세율만큼과
    자본소득의 자본소득세율만큼, 그리고 정액세를 가져갑니다. 이들은 현금이전을 받지 않습니다.

    이들의 기계도 해마다 변합니다. 다음 해의 기계 스톡은 올해의 스톡에서 감가상각률만큼 닳은 것을
    빼고 올해의 투자를 더한 것과 같습니다.
    """))
    with st.container(border=True):
        st.markdown(IN_SYMBOLS)
        st.latex(r"\max\ \sum_{t=0}^{\infty} \beta^t \Big[\ln\big(C^H_t + \phi\,G^C_t\big) + \theta_L \ln\big(1-N^H_t\big)\Big]")
        st.markdown(SUBJECT_TO)
        st.latex(r"(1+\tau^C_t)\,C^H_t + I^H_t = (1-\tau^N_t)\,w^H_t N^H_t + (1-\tau^K_t)\,R_t K^H_t - T_t")
        st.latex(r"K^H_{t+1} = (1-\delta)\,K^H_t + I^H_t, \qquad K^H_t = \frac{(1-k)\,K_t}{\lambda^H}")
    st.markdown(T(
        """
    **What high-income households do.** Two rules describe their best choices.

    The first rule balances work against leisure. Take the leisure weight, multiply it by
    effective consumption, and divide by leisure. That is what one more hour of leisure is
    worth, measured in goods. It must equal what one more hour of work brings in goods:
    their wage, reduced by the labor-tax fraction, and then divided by one plus the
    consumption-tax rate, since every good bought carries that tax.

    The second rule, the Euler equation, balances today against tomorrow. Giving up one
    unit of goods today costs the happiness that unit would have bought. Invested instead,
    it becomes a machine that next year earns the rental rate, of which the government
    keeps next year's capital-tax fraction; the machine itself is still there, except for
    the depreciation-rate fraction that wore out. Those goods buy consumption next year,
    and the whole of next year's gain is shrunk by the discount factor. At the best plan,
    the happiness lost today equals the discounted happiness gained tomorrow exactly.

    These two rules show how each tax bends behavior. The labor tax appears only in the
    first rule: it shrinks the reward for an hour of work. The capital tax appears only in
    the Euler equation: it shrinks the reward for saving. The consumption tax lowers how
    many goods an hour of work can buy, so it discourages work much as the labor tax does;
    but when its rate is the same today and tomorrow, it cancels out of the Euler equation,
    so it does not discourage saving.
    """,
        """
    **고소득 가계가 하는 일.** 두 가지 규칙이 최선의 선택을 나타냅니다.

    첫째 규칙은 노동과 여가의 균형을 잡습니다. 여가 가중치에 실효 소비를 곱하고 여가로 나누세요.
    이것이 재화로 잰 여가 한 시간의 가치입니다. 이 값은 한 시간 더 일해서 얻는 재화와 같아야
    합니다. 즉 자신의 임금에서 노동소득세만큼을 줄이고, 사는 모든 재화에 소비세가 붙으므로 1 더하기
    소비세율로 나눈 값입니다.

    둘째 규칙인 오일러 방정식은 오늘과 내일의 균형을 잡습니다. 오늘 재화 한 단위를 포기하면 그
    단위로 샀을 행복을 잃습니다. 대신 투자하면 기계가 되어 다음 해에 임대료율만큼을 벌고, 정부는
    그중 다음 해의 자본소득세율만큼을 가져갑니다. 기계 자체는 감가상각률만큼 닳은 것을 빼고 그대로
    남습니다. 이 재화로 다음 해에 소비를 사고, 다음 해의 이득 전체를 할인인자만큼 줄입니다. 최선의
    계획에서는 오늘 잃는 행복이 할인된 내일의 행복 증가와 정확히 같습니다.

    이 두 규칙은 각 세금이 행동을 어떻게 바꾸는지 보여 줍니다. 노동소득세는 첫째 규칙에만
    나타나 노동 한 시간의 보상을 줄입니다. 자본소득세는 오일러 방정식에만 나타나 저축의 보상을
    줄입니다. 소비세는 노동 한 시간으로 살 수 있는 재화를 줄이므로 노동소득세처럼 노동 의욕을
    꺾지만, 오늘과 내일의 세율이 같으면 오일러 방정식에서 상쇄되므로 저축 의욕은 꺾지 않습니다.
    """))
    with st.container(border=True):
        st.markdown(IN_SYMBOLS)
        st.markdown(T(
            r"**Step 1. Lagrangian.** Replace $I^H_t$ with $K^H_{t+1}-(1-\delta)K^H_t$ from the "
            r"law of motion, and attach a multiplier $\mu_t$ to each year's budget. $\mu_t$ is the "
            r"happiness that one more unit of goods brings in year $t$.",
            r"**1단계. 라그랑지안.** 운동법칙을 이용해 $I^H_t$를 $K^H_{t+1}-(1-\delta)K^H_t$로 바꾸고, "
            r"매년의 예산에 승수 $\mu_t$를 붙입니다. $\mu_t$는 $t$년에 재화 한 단위가 더 가져다주는 "
            r"행복입니다."
        ))
        st.latex(
            r"\begin{aligned}\mathcal{L} = \sum_{t=0}^{\infty} \beta^t \Big\{ "
            r"&\ln\big(C^H_t+\phi\,G^C_t\big) + \theta_L \ln\big(1-N^H_t\big) \\ "
            r"&+ \mu_t\Big[(1-\tau^N_t)\,w^H_t N^H_t + (1-\tau^K_t)\,R_t K^H_t "
            r"- T_t - (1+\tau^C_t)\,C^H_t - K^H_{t+1} + (1-\delta)K^H_t\Big] \Big\}\end{aligned}"
        )
        st.markdown(FOC)
        st.latex(r"\partial C^H_t:\quad \frac{1}{C^H_t+\phi\,G^C_t} = \mu_t\,(1+\tau^C_t)")
        st.latex(r"\partial N^H_t:\quad \frac{\theta_L}{1-N^H_t} = \mu_t\,(1-\tau^N_t)\,w^H_t")
        st.latex(r"\partial K^H_{t+1}:\quad \mu_t = \beta\,\mu_{t+1}\big[1+(1-\tau^K_{t+1})\,R_{t+1}-\delta\big]")
        st.markdown(T(r"**Step 3. Labor-leisure.** Divide the $\partial N^H_t$ condition by the $\partial C^H_t$ condition; $\mu_t$ cancels.",
                      r"**3단계. 노동-여가.** $\partial N^H_t$ 조건을 $\partial C^H_t$ 조건으로 나누면 $\mu_t$가 상쇄됩니다."))
        st.latex(r"\underbrace{\theta_L\,\frac{C^H_t+\phi\,G^C_t}{1-N^H_t}}_{" + LEISURE_VALUE
                 + r"} = \underbrace{\frac{(1-\tau^N_t)\,w^H_t}{1+\tau^C_t}}_{" + WORK_BUYS + r"}")
        st.markdown(T(
            r"**Step 4. Euler equation.** Substitute $\mu_t = 1/\big[(1+\tau^C_t)(C^H_t+\phi\,G^C_t)\big]$ "
            r"and the same for $t+1$ into the $\partial K^H_{t+1}$ condition.",
            r"**4단계. 오일러 방정식.** $\mu_t = 1/\big[(1+\tau^C_t)(C^H_t+\phi\,G^C_t)\big]$와 $t+1$의 같은 "
            r"식을 $\partial K^H_{t+1}$ 조건에 대입합니다."
        ))
        st.latex(r"\frac{1}{(1+\tau^C_t)(C^H_t+\phi\,G^C_t)} = "
                 r"\beta\,\frac{1+(1-\tau^K_{t+1})\,R_{t+1}-\delta}{(1+\tau^C_{t+1})(C^H_{t+1}+\phi\,G^C_{t+1})}")

    st.subheader(T("A.4 Middle- and low-income households (shares λᴹ, λᴸ)",
                   "A.4 중간소득과 저소득 가계 (비중 λᴹ, λᴸ)"))
    st.markdown(T(
        """
    **What they want.** Middle- and low-income households can neither save nor borrow on
    their own, so whatever they receive this year they spend this year. Low-income
    households own no machines. Middle-income households own the share k of the machines
    but hold it passively: high-income households decide the investment, and each year
    middle-income households receive their share of the after-tax rent less their share
    of that investment, the machines' net payout. Their
    happiness has the same two parts as high-income households': the logarithm of
    effective consumption and the leisure weight times the logarithm of leisure. Each year
    they choose how much to consume and how many hours to work to make that year's
    happiness as large as possible.

    Their budgets differ. A middle-income household spends its wage times its hours, less
    the labor tax at the fraction h of the high-income rate, plus the net payout of its
    machines, plus its part of the cash transfer, less the lump-sum tax. In the steady
    state the net payout is the real interest rate times its machines. A low-income
    household spends its wage income, less the labor tax at the fraction hᴸ of the
    high-income rate, plus its part of the cash transfer, less the lump-sum tax. The
    share g of the cash transfer goes to middle-income households and the rest to
    low-income households, divided equally among the households of each type. Both pay the consumption tax on what they
    buy. Nothing they do this year changes what they can do next year, so they solve their
    problem one year at a time.
    """,
        """
    **이들이 원하는 것.** 중간소득과 저소득 가계는 스스로 저축도 차입도 할 수 없으므로 올해 받은
    것은 올해 모두 씁니다. 저소득 가계는 기계가 없습니다. 중간소득 가계는 기계의 지분 k를 소유하지만
    수동적으로 보유합니다. 투자는 고소득 가계가 정하고, 중간소득 가계는 매년 세후 임대료 중 자기
    몫에서 그 투자 중 자기 몫을 뺀 것, 즉 기계의 순배당을 받습니다. 이들의 행복은 고소득 가계와 같은 두 부분, 즉 실효 소비의 로그와
    여가 가중치 곱하기 여가의 로그로 이루어집니다. 이들은 매년 그해의 행복이 가능한 한 커지도록
    얼마나 소비하고 몇 시간 일할지 정합니다.

    예산은 서로 다릅니다. 중간소득 가계는 임금 곱하기 노동시간에서 고소득 가계 세율의 h배인
    노동소득세를 빼고, 기계의 순배당과 현금이전 중 자기 몫을 더하고, 정액세를 뺀 만큼을 씁니다.
    정상상태에서 순배당은 실질이자율 곱하기 기계입니다. 저소득 가계는 임금소득에서 고소득 가계
    세율의 hᴸ배인 노동소득세를 빼고, 현금이전 중 자기 몫을 더하고, 정액세를 뺀 만큼을 씁니다.
    현금이전 중 비중 g는 중간소득 가계에, 나머지는 저소득 가계에 가며, 각 유형의 가계가 똑같이
    나눕니다. 둘 다 사는 것에 소비세를 냅니다. 올해 하는 일이 내년에 할 수 있는 일을 바꾸지
    않으므로, 이들은 한 해씩 문제를 풉니다.
    """))
    with st.container(border=True):
        st.markdown(IN_SYMBOLS)
        st.latex(r"\max_{C^i_t,\,N^i_t}\ \ln\big(C^i_t + \phi\,G^C_t\big) + \theta_L \ln\big(1-N^i_t\big),\qquad i=M,L")
        st.markdown(SUBJECT_TO)
        st.latex(r"(1+\tau^C_t)\,C^M_t = \big(1-h\,\tau^N_t\big)\,w^M_t N^M_t "
                 r"+ \frac{k}{\lambda^M}\Big[(1-\tau^K_t)\,R_tK_t - I_t\Big] + \frac{g\,G^T_t}{\lambda^M} - T_t")
        st.latex(r"(1+\tau^C_t)\,C^L_t = \big(1-h^L\tau^N_t\big)\,w^L_t N^L_t + \frac{(1-g)\,G^T_t}{\lambda^L} - T_t")
        st.markdown(T(
            r"Write $\tilde w^i_t$ for the after-tax wage, $\tilde w^M_t=(1-h\,\tau^N_t)\,w^M_t$ and "
            r"$\tilde w^L_t=(1-h^L\tau^N_t)\,w^L_t$, and $m^i_t$ for non-wage income, "
            r"$m^M_t=\frac{k}{\lambda^M}[(1-\tau^K_t)R_tK_t-I_t]+gG^T_t/\lambda^M-T_t$ "
            r"(the payout is $\frac{k}{\lambda^M}rK$ in steady state) and $m^L_t=(1-g)G^T_t/\lambda^L-T_t$.",
            r"세후 임금을 $\tilde w^i_t$로 씁니다: $\tilde w^M_t=(1-h\,\tau^N_t)\,w^M_t$, "
            r"$\tilde w^L_t=(1-h^L\tau^N_t)\,w^L_t$. 노동 외 소득은 $m^i_t$로 씁니다: "
            r"$m^M_t=\frac{k}{\lambda^M}[(1-\tau^K_t)R_tK_t-I_t]+gG^T_t/\lambda^M-T_t$(정상상태에서 배당은 $\frac{k}{\lambda^M}rK$), "
            r"$m^L_t=(1-g)G^T_t/\lambda^L-T_t$."
        ))
    st.markdown(T(
        """
    **What they do.** They follow the same work-versus-leisure rule as high-income
    households, each with its own after-tax wage: the leisure weight times effective
    consumption, divided by leisure, must equal the after-tax wage divided by one plus the
    consumption-tax rate.

    Putting this rule together with the budget tells us their hours directly. First add up
    their resources other than work: non-wage income (the net payout and the cash transfer
    they receive, less the lump-sum tax), plus the in-kind transfer counted at its in-kind
    value and priced at one plus the consumption-tax rate. Multiply these by the leisure
    weight and subtract the result from the after-tax wage. Then divide by the after-tax
    wage times one plus the leisure weight. What comes out is the fraction of their time
    they work; if it comes out below zero, they do not work at all.

    The rule says that the richer they are without working, the less they work. More cash
    transfer means fewer hours; a higher after-tax wage or a
    higher lump-sum tax means more. They have no Euler equation: their budget fixes
    consumption each year, so next year's interest rate and future policy do not enter
    their choices.
    """,
        """
    **이들이 하는 일.** 이들은 각자의 세후 임금으로 고소득 가계와 같은 노동-여가 규칙을 따릅니다.
    여가 가중치 곱하기 실효 소비를 여가로 나눈 값이 세후 임금을 1 더하기 소비세율로 나눈 값과
    같아야 합니다.

    이 규칙을 예산과 합치면 노동시간이 바로 나옵니다. 먼저 노동 외의 자원을 더합니다. 노동 외
    소득(받는 순배당과 현금이전에서 정액세를 뺌)에, 현물 가치로 세고 1 더하기 소비세율을 곱한
    현물이전을 더합니다. 여기에 여가 가중치를 곱해 세후 임금에서 뺍니다. 그런 다음 세후 임금 곱하기
    1 더하기 여가 가중치로 나눕니다. 그 결과가 시간 중 일하는 비율이며, 0보다 작으면 전혀 일하지
    않습니다.

    이 규칙은 일하지 않고도 부유할수록 덜 일한다는 것을 말해 줍니다. 현금이전이 많을수록
    노동시간이 줄고, 세후 임금이나 정액세가 높을수록 늘어납니다. 이들에게는 오일러 방정식이
    없습니다. 예산이 매년의 소비를 정하므로 내년의 이자율이나 미래의 정책은 이들의 선택에 들어가지
    않습니다.
    """))
    with st.container(border=True):
        st.markdown(IN_SYMBOLS)
        st.markdown(FOC.replace("Step 2", "Step 1").replace("2단계", "1단계"))
        st.latex(r"\underbrace{\theta_L\,\frac{C^i_t+\phi\,G^C_t}{1-N^i_t}}_{" + LEISURE_VALUE
                 + r"} = \underbrace{\frac{\tilde w^i_t}{1+\tau^C_t}}_{" + WORK_BUYS + r"}")
        st.markdown(T(r"**Step 2. Hours and consumption.** Substitute $C^i_t$ from the budget and solve for $N^i_t$:",
                      r"**2단계. 노동시간과 소비.** 예산에서 구한 $C^i_t$를 대입해 $N^i_t$에 대해 풉니다:"))
        st.latex(r"N^i_t = \max\Bigg\{0,\ \frac{\tilde w^i_t - \theta_L\big(m^i_t + (1+\tau^C_t)\,\phi\,G^C_t\big)}{(1+\theta_L)\,\tilde w^i_t}\Bigg\},"
                 r"\qquad C^i_t = \frac{\tilde w^i_t N^i_t + m^i_t}{1+\tau^C_t}")

    st.subheader(T("A.5 Government", "A.5 정부"))
    st.markdown(T(
        """
    **What the government does.** The government sets its total spending as a share of
    output (Control Panel item A1) and divides it into its three parts (item A2); item C changes
    that share, permanently or for a few years. Its total spending each year is exactly
    public investment plus in-kind transfer plus cash transfer. Public investment builds
    public capital the same way private investment builds machines.

    **How the government pays.** The government cannot borrow, so every year the four
    taxes together must pay for all of its spending. Item B1 fixes the share of spending
    that each tax pays for, and the four shares add up to one. The tax rates then adjust
    each year so that each tax raises exactly its share.

    The labor tax falls on high-income wages at the full rate and on middle-income wages
    at the fraction h of the rate (item B2), and on low-income wages at the fraction hᴸ
    (item B3). The lower h and hᴸ are, the higher the high-income rate must be to raise
    the same revenue. The capital tax
    falls on rental income, which high- and middle-income households receive; since the firms pay
    the private-capital elasticity's share of output as rent, the capital-tax rate is the
    capital-tax share of spending divided by that share of output. Every household pays
    the consumption tax on its consumption and the same lump-sum tax.
    """,
        """
    **정부가 하는 일.** 정부는 총지출을 산출량 대비 비중으로 정하고(제어판 항목 A1) 세 부분으로
    나눕니다(항목 A2). 항목 C는 그 비중을 영구적으로 또는 몇 년 동안 바꿉니다. 매년의 총지출은
    정확히 공공투자, 현물이전, 현금이전의 합입니다. 공공투자는 민간투자가 기계를 만드는 것과 같은
    방식으로 공공자본을 만듭니다.

    **정부가 조달하는 방법.** 정부는 차입할 수 없으므로 매년 네 가지 세금이 함께 모든 지출을
    감당해야 합니다. 항목 B1은 각 세금이 감당하는 지출의 비중을 정하며, 네 비중의 합은 1입니다.
    그러면 세율이 매년 조정되어 각 세금이 정확히 자기 몫을 거둡니다.

    노동소득세는 고소득 가계의 임금에 전체 세율로, 중간소득 가계의 임금에 세율의 h배(항목 B2)로
    부과되고, 저소득 가계의 임금에 세율의 hᴸ배(항목 B3)로 부과됩니다. h와 hᴸ가 낮을수록 같은
    세수를 거두기 위해 고소득 가계의 세율이 높아야 합니다. 자본소득세는 고소득과 중간소득 가계가 받는 임대소득에 부과되며, 기업은 산출량 중
    민간자본 탄력성의 몫을 임대료로 지불하므로 자본소득세율은 지출 중 자본소득세의 비중을 산출량 중
    그 몫으로 나눈 값입니다. 모든 가계는 자신의 소비에 소비세를 내고 같은 정액세를 냅니다.
    """))
    with st.container(border=True):
        st.markdown(IN_SYMBOLS)
        st.latex(r"G_t = I^G_t + G^C_t + G^T_t, \qquad K^G_{t+1} = (1-\delta)\,K^G_t + I^G_t")
        st.markdown(T(r"With $f^N+f^K+f^C+f^L=1$ (item B1) and $0\le h,\,h^L\le1$ (items B2, B3):",
                      r"$f^N+f^K+f^C+f^L=1$(항목 B1), $0\le h,\,h^L\le1$(항목 B2, B3)일 때:"))
        st.latex(r"\tau^N_t\big(\lambda^H w^H_t N^H_t + h\,\lambda^M w^M_t N^M_t + h^L\lambda^L w^L_t N^L_t\big) = f^N G_t")
        st.latex(r"\tau^K_t\,R_t K_t = f^K G_t \quad\Longleftrightarrow\quad \tau^K_t = \frac{f^K G_t}{\theta_K Y_t}, \qquad \tau^C_t\,C_t = f^C G_t, \qquad T_t = f^L G_t")

    st.subheader(T("A.6 Market clearing and equilibrium", "A.6 시장청산과 균형"))
    st.markdown(T(
        """
    **Adding up the households.** The island's totals come from weighting each kind of
    household by its share of the population. Total private consumption and total hours
    are the share-weighted sums over the three types. Only high- and middle-income
    households own machines, so the island's private capital is the sum of their
    share-weighted holdings, and the same holds for investment.

    **The goods market.** When we add together the households' budgets and the
    government's budget, taxes paid cancel taxes received, and wages and rents cancel the
    firm's costs. What remains is a statement about goods: output equals private
    consumption, plus private investment, plus public investment, plus in-kind transfer.
    Cash transfer is absent from this list: it uses up no goods, it only moves income to
    low- and middle-income households, who then spend it.

    **Equilibrium.** An equilibrium is a path through time of the three wages, the rental
    rate, and every quantity, along which the firms follow their hiring rules, every
    household follows its rules and its budget, the government follows its spending and
    tax rules, and the markets for each kind of labor, for capital, and for goods all
    clear in every year.
    """,
        """
    **가계를 합산하기.** 섬 전체의 총량은 각 종류의 가계를 인구 중 비중으로 가중하여 구합니다.
    총민간소비와 총노동시간은 세 유형에 대한 비중 가중합입니다. 기계는 고소득과 중간소득 가계만 소유하므로,
    섬의 민간자본은 두 유형의 보유량을 비중으로 가중한 합이며, 투자도 마찬가지입니다.

    **재화시장.** 가계들의 예산과 정부의 예산을 더하면, 내는 세금과 받는 세금이 상쇄되고 임금과
    임대료는 기업의 비용과 상쇄됩니다. 남는 것은 재화에 관한 명제입니다. 산출량은 민간소비,
    민간투자, 공공투자, 현물이전의 합과 같습니다. 현금이전은 이 목록에 없습니다. 재화를 쓰지 않고
    소득을 저소득과 중간소득 가계로 옮길 뿐이며, 받은 가계가 그것을 씁니다.

    **균형.** 균형은 세 임금, 임대료율, 모든 수량의 시간 경로로서, 그 경로를 따라 기업은 고용
    규칙을, 모든 가계는 자신의 규칙과 예산을, 정부는 지출과 조세 규칙을 따르고, 각 종류의
    노동시장, 자본시장, 재화시장이 매년 모두 청산되는 것입니다.
    """))
    with st.container(border=True):
        st.markdown(IN_SYMBOLS)
        st.latex(r"C_t = \sum_{i=H,M,L}\lambda^i C^i_t, \qquad N_t = \sum_{i=H,M,L}\lambda^i N^i_t, \qquad "
                 r"K_t = \lambda^H K^H_t + \lambda^M K^M_t, \qquad K^M_t = \frac{k\,K_t}{\lambda^M}")
        st.latex(r"Y_t = C_t + I_t + I^G_t + G^C_t \qquad (G^T_t "
                 + T(r"\text{ does not appear}", r"\text{는 나타나지 않음}") + r")")

    st.subheader(T("A.7 Steady state, calibration and transition", "A.7 정상상태, 보정, 이행"))
    st.markdown(T(
        """
    **The steady state.** Suppose the island has settled down so that nothing changes from
    one year to the next. Then the Euler equation becomes very simple: the rental rate,
    after the capital tax has taken its fraction, must equal the real interest rate plus
    the depreciation rate. This fixes the rental rate and so the ratio of machines to
    output. A higher capital-tax rate means fewer machines. Public capital settles where
    public investment just replaces what wears out. With these known, the work-versus-leisure
    rules, the wages and the budgets determine how many hours each type works and how
    much it consumes.

    **Calibration.** A few numbers are chosen so that the default benchmark looks like
    Korea's economy, and are then held fixed for every other setting. The leisure weight,
    the secondary market's elasticity and the skill weight are set so that total hours are
    one third of everyone's time, the middle-income wage is half the high-income wage, and
    the low-income wage is half the middle-income wage. The real interest rate is set so
    that private consumption is half of output. Total factor productivity is set so that
    output is ₩3,000 trillion; with government spending at 30% of output, that is ₩900
    trillion of spending.

    **Why the depreciation rate is 10%.** Ten percent a year is more than machines and
    buildings actually wear out, about 5 to 6 percent. But the island does not grow, so in
    its steady state investment only replaces what wears out, while a real, growing economy
    also invests to add to its capital. The depreciation rate here stands in for both:
    actual depreciation plus trend growth, roughly 6 plus 3 to 4 percent. The data targets
    above already fix private investment at 26% of output, so the depreciation rate only
    decides how large the capital stock is. At 10%, private and public capital together are
    about 3.2 times output, close to the data; at 6% they would be about 5.3 times output,
    and the real interest rate would have to fall to about 1.6% to keep consumption at half
    of output.

    **The transition.** When the government changes its policy, machines and public
    capital can change only slowly, year by year, through investment, while consumption,
    hours, wages, and the rental rate can jump at once. The app finds the one path along
    which every rule holds in every year and the island converges to its new steady state.
    That path is what the transition charts in Section S2 show.
    """,
        """
    **정상상태.** 섬이 자리를 잡아 해마다 아무것도 변하지 않는다고 해 봅시다. 그러면 오일러
    방정식이 아주 단순해집니다. 자본소득세가 자기 몫을 가져간 뒤의 임대료율이 실질이자율과
    감가상각률의 합과 같아야 합니다. 이것이 임대료율과 산출량 대비 기계의 비율을 정합니다.
    자본소득세율이 높으면 기계가 줄어듭니다. 공공자본은 공공투자가 닳는 부분을 딱 대체하는 수준에서
    자리를 잡습니다. 이것들을 알면 노동-여가 규칙, 임금, 예산이 각 유형이 몇 시간 일하고 얼마나
    소비하는지를 정합니다.

    **보정.** 몇 가지 수는 기본 기준 경제가 한국 경제와 비슷해 보이도록 정하고, 다른 모든 설정에서
    고정합니다. 여가 가중치, 2차 노동시장의 탄력성, 숙련 가중치는 총노동시간이 모든 사람의 시간 중
    3분의 1이 되고, 중간소득 임금이 고소득 임금의 절반, 저소득 임금이 중간소득 임금의 절반이 되도록
    정합니다. 실질이자율은 민간소비가 산출량의 절반이 되도록 정합니다. 총요소생산성은 산출량이
    3,000조 원이 되도록 정하며, 정부지출이 산출량의 30%이므로 지출은 900조 원입니다.

    **감가상각률이 10%인 이유.** 연 10%는 기계와 건물이 실제로 닳는 비율인 약 5~6%보다
    높습니다. 그러나 이 섬은 성장하지 않으므로 정상상태에서 투자는 닳은 부분을 대체할 뿐인 반면,
    실제로 성장하는 경제는 자본을 늘리기 위해서도 투자합니다. 여기서 감가상각률은 둘을 함께
    나타냅니다. 실제 감가상각에 추세 성장률을 더한 값, 대략 6%에 3~4%를 더한 값입니다. 위의 자료
    목표가 이미 민간투자를 산출량의 26%로 정하므로, 감가상각률은 자본스톡의 크기만 정합니다.
    10%이면 민간자본과 공공자본의 합이 산출량의 약 3.2배로 자료에 가깝지만, 6%이면 약 5.3배가 되고,
    소비를 산출량의 절반으로 유지하려면 실질이자율이 약 1.6%로 내려가야 합니다.

    **이행.** 정부가 정책을 바꾸면 기계와 공공자본은 투자를 통해 해마다 천천히만 변할 수 있고,
    소비, 노동시간, 임금, 임대료율은 즉시 뛸 수 있습니다. 앱은 모든 규칙이 매년 성립하고 섬이 새
    정상상태로 수렴하는 단 하나의 경로를 찾습니다. S2의 이행경로 그래프가 보여 주는 것이 그
    경로입니다.
    """))
    with st.container(border=True):
        st.markdown(IN_SYMBOLS)
        st.markdown(T(r"With all variables constant and $\beta=1/(1+r)$:",
                      r"모든 변수가 일정하고 $\beta=1/(1+r)$이면:"))
        st.latex(r"(1-\tau^K)\,R = r + \delta \quad\Longrightarrow\quad \frac{K}{Y} = \frac{(1-\tau^K)\,\theta_K}{r+\delta},"
                 r"\qquad K^G = \frac{I^G}{\delta}")
        st.markdown(T(r"Calibration targets of the default benchmark:",
                      r"기본 기준 경제의 보정 목표:"))
        st.latex(r"N = \tfrac13,\quad \frac{w^M}{w^H} = \frac{w^L}{w^M} = \tfrac12,\quad \frac{C}{Y}=0.5,"
                 r"\quad Y = 3000,\quad G = 900\ (\text{" + T("₩ trillion", "조 원") + r"})")
        st.latex(r"\delta = 0.10 \approx \delta_{\text{" + T("actual", "실제") + r"}} + g, \qquad "
                 r"\frac{K+K^G}{Y} = \frac{I/Y + I^G/Y}{\delta} = \frac{0.26+0.06}{0.10} = 3.2")
        st.markdown(T(
            r"$K_0$ and $K^G_0$ are given by the old steady state; consumption, hours, wages and "
            r"$R_t$ may jump at $t=0$. The transition path satisfies every condition of A.2–A.6 "
            r"for all $t\ge0$ and converges to the new steady state as $t\to\infty$.",
            r"$K_0$와 $K^G_0$는 기존 정상상태에서 주어지며, 소비, 노동시간, 임금, $R_t$는 $t=0$에서 뛸 수 "
            r"있습니다. 이행경로는 모든 $t\ge0$에 대해 A.2~A.6의 모든 조건을 만족하고, $t\to\infty$일 때 "
            r"새 정상상태로 수렴합니다."
        ))
