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
    # padding absorbs KaTeX's 1-2px overhang, so equations that fit show no scrollbar and
    # nothing is cut at the bottom.
    # In a high-contrast theme (e.g. Windows contrast themes) the browser paints a strip
    # behind each text, which would hide the letters under hats and bars.
    st.markdown(
        "<style>"
        '[data-testid="stMarkdownContainer"]:has(> .katex-display)'
        " { min-width: 0; max-width: 100%; overflow-x: auto; overflow-y: hidden; }"
        " .katex-display { padding: 0 4px 8px; max-width: 100%; overflow-x: auto; overflow-y: hidden; }"
        # Except on a phone, a formula in the text or a table stays on one line.
        " @media (min-width: 640px)"
        " { p .katex, li .katex, td .katex { white-space: nowrap; } }"
        " @media (forced-colors: active)"
        " { .katex { forced-color-adjust: none; color: CanvasText; } }"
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

    def to_other_language():
        """Switches the Appendix's language, as the button under the app's title does;
        the URL keeps the choice."""
        st.session_state["lang"] = "en" if ko else "ko"
        st.query_params["lang"] = st.session_state["lang"]

    st.button(T("🌐 한국어로 보기", "🌐 View in English"), on_click=to_other_language)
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
    Control Panel item A3 (20% by default), to middle-income households. Public capital is a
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
    fraction hᴸ, chosen in item B3 (a fifth by default). Think of the labor tax as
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
    그리고 제어판 항목 A3에서 정하는 비중(기본값 20%)만큼 중간소득 가계에 지급하는 돈인
    현금이전입니다. 공공자본은 공공투자로 시간이 지나며 쌓이는 스톡입니다.

    가계는 현물이전을 스스로 사는 재화보다 낮게 평가할 수 있습니다. 0과 1 사이의 수인 현물
    가치는 현물이전 한 단위가 가계에게 자신의 소비 몇 단위만큼의 가치가 있는지를 나타냅니다.
    1이면 정부가 준 한 끼는 스스로 산 한 끼만큼 좋고, 0이면 정부의 선물은 가계에게 아무 가치가
    없습니다.

    합이 1인 세 인구 비중은 섬의 몇 %가 고소득, 중간소득, 저소득인지를 나타냅니다.

    정부에게는 네 가지 세금이 있습니다. 노동소득세율은 정부가 고소득 가계의 임금에서 가져가는
    비율이며, 중간소득 가계는 그 세율의 h배를 내고(h는 제어판 항목 B2에서 정하며 기본값은 절반),
    저소득 가계는 hᴸ배를 냅니다(hᴸ는 항목 B3에서 정하며 기본값은 5분의 1). 노동소득세는 거의 모든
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
    | $k$ | Share of private capital owned by middle-income households (item D3); high-income households own $1-k$ |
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
    | $k$ | 민간자본 중 중간소득 가계의 지분(항목 D3); 고소득 가계는 $1-k$를 소유 |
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
        st.markdown(T("**How to read the Greek letters**", "**그리스 문자 읽는 법**"))
        st.markdown(T(
            r"""
    | Letter | Name | Pronunciation | English letter | In this model |
    |---|---|---|---|---|
    | $\alpha$ | alpha | AL-fuh | a | Skill weight of high-income labor |
    | $\beta$ | beta | BAY-tuh | b | Discount factor |
    | $\delta$ | delta | DEL-tuh | d | Depreciation rate |
    | $\varepsilon$ | epsilon | EP-sih-lon | e (short, as in *pet*) | Elasticity of low-income labor supply (A.11) |
    | $\eta$ | eta | AY-tuh | e (long; it is not an *n*) | Consumption habit (D7, A.12) |
    | $\theta$ | theta | THAY-tuh, *th* as in *think* | th | Output elasticities; weight on leisure $\theta_L$ |
    | $\lambda$ | lambda | LAM-duh, the *b* is silent | l | Population shares |
    | $\mu$ | mu | MYOO | m | Value of one more unit of goods (A.3); welfare gain (A.10) |
    | $\pi$ | pi | PIE | p | Employers' profit (A.11) |
    | $\rho$ | rho | ROH | r | Substitution parameter $(\sigma-1)/\sigma$ (A.2); after-tax return (A.12) |
    | $\sigma$ | sigma | SIG-muh | s | Elasticity of substitution |
    | $\tau$ | tau | TOW, rhymes with *cow* | t | Tax rates |
    | $\phi$ | phi | FYE, rhymes with *pie*; also FEE | ph (the sound *f*) | Value of in-kind transfer (D1) |
    | $\Delta$ | capital delta | DEL-tuh | D | Change in a variable, as in $\Delta X/\Delta G$ |
    | $\Sigma$ | capital sigma | SIG-muh | S | Sum, written $\sum$ |
    | $\Phi$ | capital phi | FYE | Ph | Coefficients of the linear path (A.9) |
    """,
            r"""
    | 문자 | 영어 이름 | 읽기 | 영어 발음 | 영어 알파벳 | 이 모형에서의 의미 |
    |---|---|---|---|---|---|
    | $\alpha$ | alpha | 알파 | AL-fuh | a | 고소득 노동의 숙련 가중치 |
    | $\beta$ | beta | 베타 | BAY-tuh | b | 할인인자 |
    | $\delta$ | delta | 델타 | DEL-tuh | d | 감가상각률 |
    | $\varepsilon$ | epsilon | 엡실론 | EP-sih-lon | e(짧은 소리) | 저소득 노동공급의 탄력성(A.11) |
    | $\eta$ | eta | 에타 | AY-tuh | e(긴 소리, *n*이 아님) | 소비 습관(D7, A.12) |
    | $\theta$ | theta | 세타 | THAY-tuh | th | 산출 탄력성, 여가의 가중치 $\theta_L$ |
    | $\lambda$ | lambda | 람다 | LAM-duh | l | 인구 비중 |
    | $\mu$ | mu | 뮤 | MYOO | m | 재화 한 단위의 가치(A.3), 후생 이득(A.10) |
    | $\pi$ | pi | 파이 | PIE | p | 고용주의 이윤(A.11) |
    | $\rho$ | rho | 로 | ROH | r | 대체 모수 $(\sigma-1)/\sigma$(A.2), 세후 수익률(A.12) |
    | $\sigma$ | sigma | 시그마 | SIG-muh | s | 대체탄력성 |
    | $\tau$ | tau | 타우 | TOW | t | 세율 |
    | $\phi$ | phi | 파이 또는 피 | FYE | ph(*f* 소리) | 현물이전의 가치(D1) |
    | $\Delta$ | capital delta | 델타(대문자) | DEL-tuh | D | 변수의 변화, 예: $\Delta X/\Delta G$ |
    | $\Sigma$ | capital sigma | 시그마(대문자) | SIG-muh | S | 합, $\sum$로 씀 |
    | $\Phi$ | capital phi | 파이(대문자) | FYE | Ph | 선형화한 경로의 계수(A.9) |
    """))
        st.caption(T("The syllable in capitals is stressed. $\\phi$ is the same letter as φ on the "
                     "Control Panel; only the font differs.",
                     "대문자로 쓴 음절에 강세가 있습니다. $\\phi$는 제어판의 φ와 같은 문자이며 글꼴만 다릅니다."))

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
            r"&+ \mu_t\Big[(1-\tau^N_t)\,w^H_t N^H_t + (1-\tau^K_t)\,R_t K^H_t - T_t \\ "
            r"&\qquad\quad - (1+\tau^C_t)\,C^H_t - K^H_{t+1} + (1-\delta)K^H_t\Big] \Big\}\end{aligned}"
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
        st.markdown(T(r"Write $\tilde w^i_t$ for the after-tax wage:",
                      r"세후 임금을 $\tilde w^i_t$로 씁니다."))
        st.latex(r"\tilde w^M_t = \big(1-h\,\tau^N_t\big)\,w^M_t, \qquad \tilde w^L_t = \big(1-h^L\tau^N_t\big)\,w^L_t")
        st.markdown(T(r"Write $m^i_t$ for non-wage income:", r"노동 외 소득은 $m^i_t$로 씁니다."))
        st.latex(r"m^M_t = \frac{k}{\lambda^M}\Big[(1-\tau^K_t)\,R_tK_t - I_t\Big] + \frac{g\,G^T_t}{\lambda^M} - T_t, "
                 r"\qquad m^L_t = \frac{(1-g)\,G^T_t}{\lambda^L} - T_t")
        st.markdown(T(r"In steady state the payout, the first term of $m^M_t$, is $\frac{k}{\lambda^M}rK$.",
                      r"정상상태에서 배당, 즉 $m^M_t$의 첫 항은 $\frac{k}{\lambda^M}rK$입니다."))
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
    output (Control Panel item A1) and divides it into its three parts (item A2). Item C
    changes that share by C1 percentage points, permanently or for a few years (item C2), and
    item C3 splits the change across the three parts (left at zero, it is split like item A2).
    Its total spending each year is exactly
    public investment plus in-kind transfer plus cash transfer. Public investment builds
    public capital the same way private investment builds machines.

    **How the government pays.** The government cannot borrow, so every year the four
    taxes together must pay for all of its spending. Item B1 fixes the share of spending
    that each tax pays for, and the four shares add up to one. The tax rates then adjust
    each year so that each tax raises exactly its share.

    Item C4 says which taxes pay for the change in item C. Each tax keeps paying its B1
    share of the spending at the benchmark's G/Y and pays its C4 share of the change on top.
    A C4 share may be negative, a cut in one tax that the others pay for, as long as no
    tax's total revenue turns negative. Left at zero, the change is financed like item B1.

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
    나눕니다(항목 A2). 항목 C는 그 비중을 C1 %포인트만큼 영구적으로 또는 몇 년 동안(항목 C2)
    바꾸며, 항목 C3은 그 변화분을 세 부분에 배분합니다(모두 0이면 항목 A2처럼 나눔). 매년의 총지출은
    정확히 공공투자, 현물이전, 현금이전의 합입니다. 공공투자는 민간투자가 기계를 만드는 것과 같은
    방식으로 공공자본을 만듭니다.

    **정부가 조달하는 방법.** 정부는 차입할 수 없으므로 매년 네 가지 세금이 함께 모든 지출을
    감당해야 합니다. 항목 B1은 각 세금이 감당하는 지출의 비중을 정하며, 네 비중의 합은 1입니다.
    그러면 세율이 매년 조정되어 각 세금이 정확히 자기 몫을 거둡니다.

    항목 C4는 항목 C의 변화분을 어떤 세금으로 조달할지 정합니다. 각 세금은 기준 경제의 G/Y에서의
    지출 중 B1 비중을 계속 감당하고, 그 위에 변화분 중 C4 비중을 더 감당합니다. C4 비중은 음수일 수도
    있으며, 이는 한 세금을 줄이고 다른 세금이 그만큼 더 거두는 것입니다. 단, 어느 세금의 총세수도
    음수가 될 수는 없습니다. 모두 0이면 변화분은 항목 B1처럼 조달합니다.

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
        st.markdown(T(r"With item C4, $d^N+d^K+d^C+d^L=1$, the change $\Delta s = $ C1 in $G/Y=s$ is financed by "
                      r"the shares $d^X$. In the new steady state each $f^X$ above becomes",
                      r"항목 C4, $d^N+d^K+d^C+d^L=1$이 있으면 $G/Y=s$의 변화분 $\Delta s = $ C1을 비중 $d^X$로 "
                      r"조달합니다. 새 정상상태에서 위의 각 $f^X$는 다음으로 바뀝니다."))
        st.latex(r"f^X_{\text{" + T("new", "새") + r"}} = \frac{s\,f^X + \Delta s\,d^X}{s+\Delta s} \ \ge 0,"
                 r"\qquad X = N, K, C, L")
        st.markdown(T(r"During a temporary change, each tax instead raises $f^X G_0 + d^X\,(G_t - G_0)$, "
                      r"where $G_0$ is spending at the benchmark's $G/Y$.",
                      r"일시적 변화 동안에는 각 세금이 대신 $f^X G_0 + d^X\,(G_t - G_0)$를 거둡니다. "
                      r"여기서 $G_0$는 기준 경제의 $G/Y$에서의 지출입니다."))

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
        st.latex(r"C_t = \sum_{i=H,M,L}\lambda^i C^i_t, \qquad N_t = \sum_{i=H,M,L}\lambda^i N^i_t,")
        st.latex(r"K_t = \lambda^H K^H_t + \lambda^M K^M_t, \qquad K^M_t = \frac{k\,K_t}{\lambda^M}")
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

    st.subheader(T("A.8 Every number in the default benchmark", "A.8 기본 기준 경제의 모든 수치"))
    st.markdown(T(
        """
    The table lists every parameter of the default benchmark: its value, the Control Panel
    item that sets it (if any), and where the value comes from. **Set by you** means it is
    a policy or household setting you can change on the panel; the ⚙ Benchmark dialog
    changes the benchmark's own value. **Calibrated** means the app solves for it so the
    benchmark hits the targets in A.7; it is then held fixed in every other setting, so
    that a change you make shows up as a real change in hours, wages or output instead of
    being undone by recalibration. **Fixed** means it is chosen once from outside evidence.
    """,
        """
    아래 표는 기본 기준 경제의 모든 모수를 그 값, 그것을 정하는 제어판 항목(있으면), 그리고 값의
    근거와 함께 보여 줍니다. **사용자 설정**은 제어판에서 바꿀 수 있는 정책 또는 가계 설정이며,
    ⚙ 기준 경제 대화상자는 기준 경제 자체의 값을 바꿉니다. **보정**은 기준 경제가 A.7의 목표를
    맞추도록 앱이 풀어서 구하는 값이며, 그 뒤 다른 모든 설정에서 고정됩니다. 그래야 사용자가 바꾼
    설정이 재보정으로 상쇄되지 않고 노동시간, 임금, 산출량의 실제 변화로 나타납니다. **고정**은
    외부 근거에서 한 번 정한 값입니다.
    """))
    st.markdown(T(
        r"""
| Symbol | Value | Item | Kind | Meaning and source |
|---|---|---|---|---|
| $G/Y$ | 30% | A1 | Set by you | Government spending as a share of output; Korea's general-government spending is about 30% of GDP |
| $f^{IG}, f^{GC}, f^{GT}$ | 20 / 60 / 20% | A2 | Set by you | Composition of $G$: public investment, in-kind transfer, cash transfer |
| $g$ | 20% | A3 | Set by you | Share of the cash transfer paid to middle-income households |
| $f^N, f^K, f^C, f^L$ | 50 / 30 / 20 / 0% | B1 | Set by you | Shares of $G$ raised by the labor, capital, consumption and lump-sum taxes |
| $h$ | 50% | B2 | Set by you | Middle-income labor-tax rate as a share of $\tau^N$ |
| $h^L$ | 20% | B3 | Set by you | Low-income labor-tax rate as a share of $\tau^N$ (about 8% of wages) |
| $\phi$ | 0.5 | D1 | Set by you | Goods value of one unit of in-kind transfer to households |
| $\lambda^M, \lambda^L$ | 0.5, 0.3 | D2a, D2b | Set by you | Population shares; $\lambda^H = 0.2$ (top 20%, middle 50%, bottom 30%) |
| $k$ | 30% | D3 | Set by you | Middle-income share of private capital; the top 20% hold about 70% |
| $\theta_G$ | 0.10 | D4 | Set by you | Output elasticity of public capital; estimates are about 0.05–0.15 |
| $w_{\min}$ | None | D5 | Set by you | Minimum wage: none, or introduced at a % of the default benchmark's competitive low-income wage (A.11) |
| $n$ | $\infty$ | D6 | Set by you | Employers in the low-income labor market; $\infty$ = competitive (A.11) |
| $\eta$ | 0 | D7 | Set by you | Consumption habit of high-income households; 0 = none (A.12) |
| $\theta_N = \theta_1+\theta_2$ | 0.58 | — | Fixed | Labor's share of output (Korea's adjusted labor share) |
| $\theta_K$ | 0.42 | — | Fixed | Private capital's share of output, $1-\theta_N$ |
| $\sigma$ | 1.4 | — | Fixed | Elasticity of substitution between high- and middle-income labor (Katz–Murphy) |
| $\delta$ | 0.10 | — | Fixed | Depreciation rate plus trend growth (A.7) |
| $\theta_L$ | 1.231 | — | Calibrated | Leisure weight; gives total hours $N = 1/3$ |
| $\theta_1,\ \theta_2$ | 0.520, 0.060 | — | Calibrated | Output shares of the primary and secondary labor markets; give $w^L = \tfrac12 w^M$ |
| $\alpha$ | 0.497 | — | Calibrated | Weight of high-income labor in the primary market; gives $w^M = \tfrac12 w^H$ |
| $r$ | 2.69% | — | Calibrated | Real interest rate; gives $C/Y = 50\%$. Then $\beta = 1/(1+r) = 0.974$ |
| $\bar A$ | 229.2 | — | Calibrated | Total factor productivity; gives $Y = ₩3{,}000$ trillion |
| $\bar K^G$ | ₩900 trillion | — | Calibrated | Reference public capital, half the benchmark's $K^G$ |
""",
        r"""
| 기호 | 값 | 항목 | 종류 | 의미와 근거 |
|---|---|---|---|---|
| $G/Y$ | 30% | A1 | 사용자 설정 | 산출량 대비 정부지출; 한국 일반정부 지출은 GDP의 약 30% |
| $f^{IG}, f^{GC}, f^{GT}$ | 20 / 60 / 20% | A2 | 사용자 설정 | $G$의 구성: 공공투자, 현물이전, 현금이전 |
| $g$ | 20% | A3 | 사용자 설정 | 현금이전 중 중간소득 가계에 지급되는 비중 |
| $f^N, f^K, f^C, f^L$ | 50 / 30 / 20 / 0% | B1 | 사용자 설정 | 노동소득세, 자본소득세, 소비세, 정액세가 거두는 $G$의 비중 |
| $h$ | 50% | B2 | 사용자 설정 | $\tau^N$ 대비 중간소득 가계의 노동소득세율 |
| $h^L$ | 20% | B3 | 사용자 설정 | $\tau^N$ 대비 저소득 가계의 노동소득세율(임금의 약 8%) |
| $\phi$ | 0.5 | D1 | 사용자 설정 | 가계가 현물이전 한 단위를 재화로 평가하는 가치 |
| $\lambda^M, \lambda^L$ | 0.5, 0.3 | D2a, D2b | 사용자 설정 | 인구 비중; $\lambda^H = 0.2$(상위 20%, 중간 50%, 하위 30%) |
| $k$ | 30% | D3 | 사용자 설정 | 민간자본 중 중간소득 가계의 지분; 상위 20%가 약 70% 보유 |
| $\theta_G$ | 0.10 | D4 | 사용자 설정 | 공공자본의 산출 탄력성; 추정치는 약 0.05~0.15 |
| $w_{\min}$ | 없음 | D5 | 사용자 설정 | 최저임금: 없음, 또는 기본 기준 경제의 경쟁 저소득 가계 임금 대비 %로 도입(A.11) |
| $n$ | $\infty$ | D6 | 사용자 설정 | 저소득 노동시장의 고용주 수; $\infty$ = 경쟁(A.11) |
| $\eta$ | 0 | D7 | 사용자 설정 | 고소득 가계의 소비 습관; 0 = 없음(A.12) |
| $\theta_N = \theta_1+\theta_2$ | 0.58 | — | 고정 | 산출량 중 노동의 몫(한국의 조정 노동소득분배율) |
| $\theta_K$ | 0.42 | — | 고정 | 산출량 중 민간자본의 몫, $1-\theta_N$ |
| $\sigma$ | 1.4 | — | 고정 | 고소득과 중간소득 노동 사이의 대체탄력성(Katz–Murphy) |
| $\delta$ | 0.10 | — | 고정 | 감가상각률과 추세 성장률의 합(A.7) |
| $\theta_L$ | 1.231 | — | 보정 | 여가 가중치; 총노동시간 $N = 1/3$을 맞춤 |
| $\theta_1,\ \theta_2$ | 0.520, 0.060 | — | 보정 | 1차, 2차 노동시장의 산출 몫; $w^L = \tfrac12 w^M$을 맞춤 |
| $\alpha$ | 0.497 | — | 보정 | 1차 시장에서 고소득 노동의 가중치; $w^M = \tfrac12 w^H$를 맞춤 |
| $r$ | 2.69% | — | 보정 | 실질이자율; $C/Y = 50\%$를 맞춤. 이때 $\beta = 1/(1+r) = 0.974$ |
| $\bar A$ | 229.2 | — | 보정 | 총요소생산성; $Y = 3{,}000$조 원을 맞춤 |
| $\bar K^G$ | 900조 원 | — | 보정 | 공공자본의 기준량, 기준 경제 $K^G$의 절반 |
"""))
    st.markdown(T(
        """
    The resulting benchmark: private capital ₩7,800 trillion (2.6 times output), public
    capital ₩1,800 trillion, private investment ₩780 trillion, consumption ₩1,500 trillion.
    The tax rates that balance the budget are τᵏ = 21.4% on rental income, τⁿ = 39.2% on
    high-income wages (19.6% middle, 7.8% low) and τᶜ = 12.0% on consumption. Hours per
    person are 0.35 for high-income, 0.38 for middle-income and 0.25 for low-income
    households.
    """,
        """
    그 결과 기준 경제는 민간자본 7,800조 원(산출량의 2.6배), 공공자본 1,800조 원, 민간투자 780조 원,
    소비 1,500조 원입니다. 예산을 맞추는 세율은 임대소득에 대한 τᵏ = 21.4%, 고소득 가계 임금에 대한
    τⁿ = 39.2%(중간소득 19.6%, 저소득 7.8%), 소비에 대한 τᶜ = 12.0%입니다. 1인당 노동시간은 고소득
    가계 0.35, 중간소득 가계 0.38, 저소득 가계 0.25입니다.
    """))
    with st.container(border=True):
        st.markdown(IN_SYMBOLS)
        st.markdown(T(r"How the real interest rate follows from $C/Y$: investment is what is left of output,",
                      r"$C/Y$에서 실질이자율이 정해지는 방법: 투자는 산출량에서 남는 부분이며,"))
        st.latex(r"\frac{I}{Y} = 1 - \frac{C}{Y} - \frac{G}{Y}\big(f^{IG}+f^{GC}\big) = 1-0.5-0.30\times0.8 = 0.26,")
        st.latex(r"\frac{I}{Y} = \delta\,\frac{K}{Y} = \frac{\delta\,(1-\tau^K)\,\theta_K}{r+\delta}")
        st.latex(r"\Longrightarrow\quad r = \frac{\delta\,(1-\tau^K)\,\theta_K}{I/Y} - \delta"
                 r" = \frac{0.10\times0.330}{0.26} - 0.10 = 2.69\%,")
        st.markdown(T(r"with $(1-\tau^K)\theta_K = \theta_K - f^K\,G/Y = 0.42 - 0.09 = 0.33$. "
                      r"The CES aggregator uses $\rho = (\sigma-1)/\sigma = 0.286$.",
                      r"여기서 $(1-\tau^K)\theta_K = \theta_K - f^K\,G/Y = 0.42 - 0.09 = 0.33$입니다. "
                      r"CES 결합식은 $\rho = (\sigma-1)/\sigma = 0.286$을 씁니다."))

    st.subheader(T("A.9 How the app solves the model", "A.9 앱이 모형을 푸는 방법"))
    st.markdown(T(
        """
    **The steady state.** For any setting on the panel, the app finds the steady state by
    Newton's method: it guesses the hours of the three types and the labor-tax rate
    (the other tax rates and the capital stock follow from A.7), and corrects the guess
    until every condition of A.2–A.6 holds with all variables constant, to about 13 decimal places. If no guess works, because a
    tax rate would have to reach 100% or some household would have nothing to consume,
    the page says no equilibrium exists and explains why.

    **Which economies are compared.** Section S1 compares two steady states: **(A) the
    benchmark** and **(B) the current settings** of the panel, with the calibrated numbers
    of A.8 the same in both. Sections S2 and S3 then apply the change in item C to an
    economy. Items C1 to C4 say how much G/Y changes, for how long, how the change is
    split across Iᴳ, Gᶜ and Gᵀ (left at zero, it is split like item A2), and which taxes
    finance it (left at zero, it is financed like item B1). A temporary change
    lasts the chosen number of years and then G/Y returns to item A1; every other setting
    is treated as permanent, because nothing in the model makes a tax mix or a population
    share revert.

    **The path.** Along the transition, every condition holds every year, but the system
    is too large to solve exactly year by year. The app instead takes the first-order
    (log-linear) approximation of every condition around the destination steady state,
    computed numerically by nudging each variable up and down by a millionth. Private
    capital is the slow-moving state, high-income consumption the forward-looking choice,
    and the three spending parts are the forcing. Public capital follows its own law of
    motion given public investment. The approximation gives a linear system with one
    stable and one unstable root; the app picks the unique path that starts from the
    old capital stock and stays on the stable branch (the saddle path), so the island
    converges. Every other variable, such as hours, wages, the tax rates and each
    household's income, is then read off this path. If the stable root is missing, at
    extreme tax rates, the page still shows the exact steady-state comparisons and
    long-run multipliers but skips the paths and impact multipliers.
    """,
        """
    **정상상태.** 제어판의 어떤 설정이든 앱은 뉴턴 방법으로 정상상태를 찾습니다. 세 유형의
    노동시간과 노동소득세율을 추측하고(다른 세율과 자본스톡은 A.7에서 바로 나옴), 모든 변수가 일정할 때 A.2~A.6의 모든 조건이 소수점
    약 13자리까지 성립할 때까지 추측을 고칩니다. 세율이 100%에 이르러야 하거나 어떤 가계에 소비할
    것이 남지 않아 어떤 추측도 통하지 않으면, 페이지는 균형이 존재하지 않는다고 알리고 그 이유를
    설명합니다.

    **어떤 경제를 비교하는가.** S1은 두 정상상태, 즉 **(A) 기준 경제**와 제어판의 **(B) 현재
    설정**을 비교하며, 둘 다 A.8의 보정값이 같습니다. 이어서 S2와 S3은 항목 C의 변화를 경제에
    적용합니다. 항목 C1~C4는 G/Y가 얼마나, 얼마 동안 변하는지, 그 변화를 Iᴳ, Gᶜ, Gᵀ에
    어떻게 나누는지(모두 0이면 항목 A2처럼 나눔), 그리고 어떤 세금으로 조달하는지(모두 0이면
    항목 B1처럼 조달)를 정합니다. 일시적 변화는 정한 연수 동안 지속된 뒤
    G/Y가 항목 A1로 돌아갑니다. 다른 모든 설정은 영구적인 것으로 다룹니다. 모형 안에는 세입 구성이나
    인구 비중을 되돌릴 장치가 없기 때문입니다.

    **경로.** 이행경로에서는 모든 조건이 매년 성립하지만, 체계가 너무 커서 해마다 정확히 풀 수는
    없습니다. 대신 앱은 도착 정상상태 주위에서 모든 조건의 1차(로그선형) 근사를 구하는데, 각 변수를
    100만분의 1만큼 올리고 내려서 수치적으로 계산합니다. 민간자본은 천천히 움직이는 상태변수,
    고소득 가계의 소비는 앞을 내다보는 선택변수, 세 지출 부분은 외생적 충격입니다. 공공자본은
    공공투자가 주어지면 자기 운동법칙을 따릅니다. 이 근사는 안정근 하나와 불안정근 하나를 갖는
    선형체계를 줍니다. 앱은 옛 자본스톡에서 출발해 안정 가지에 머무는 유일한 경로(안장경로)를
    골라 섬이 수렴하게 합니다. 노동시간, 임금, 세율, 각 가계의 소득 같은 다른 모든 변수는 이
    경로에서 읽어 냅니다. 극단적인 세율에서 안정근이 없으면, 페이지는 정확한 정상상태 비교와 장기
    승수는 그대로 보여 주고 경로와 충격 승수만 생략합니다.
    """))
    with st.container(border=True):
        st.markdown(IN_SYMBOLS)
        st.markdown(T(r"With hats for log-deviations from the destination steady state, "
                      r"$\hat k_t = \ln(K_t/K)$, $\hat c_t$ for high-income consumption and "
                      r"$u_t = (\Delta I^G_t, \Delta G^C_t, \Delta G^T_t)/G$:",
                      r"도착 정상상태로부터의 로그편차를 모자로 쓰면, $\hat k_t = \ln(K_t/K)$, "
                      r"$\hat c_t$는 고소득 가계의 소비, $u_t = (\Delta I^G_t, \Delta G^C_t, \Delta G^T_t)/G$일 때:"))
        st.latex(r"\hat k_{t+1} = \Phi_{kk}\hat k_t + \Phi_{kc}\hat c_t + \Phi_{ku}\cdot u_t + \Phi_{kg}\,\widehat{kg}_t,"
                 r"\qquad \widehat{kg}_{t+1} = (1-\delta)\,\widehat{kg}_t + \delta\,\frac{\Delta I^G_t}{I^G}")
        st.latex(r"\hat c_t = a_c\,\hat c_{t+1} + a_k\,\hat k_{t+1} + a_u\cdot u_{t+1} + a_g\,\widehat{kg}_{t+1} + \dots"
                 r"\qquad(\text{" + T("linearized Euler equation", "선형화한 오일러 방정식") + r"})")
        st.markdown(T(r"Given $\hat k_0$ and $\widehat{kg}_0$ from the old steady state, $\hat c_0$ is "
                      r"the unique value that keeps $(\hat k_t, \hat c_t)$ bounded (Blanchard–Kahn).",
                      r"옛 정상상태에서 $\hat k_0$와 $\widehat{kg}_0$가 주어지면, $\hat c_0$는 "
                      r"$(\hat k_t, \hat c_t)$가 유계로 남게 하는 유일한 값입니다(Blanchard–Kahn)."))

    st.subheader(T("A.10 What the app reports", "A.10 앱이 보여 주는 것"))
    st.markdown(T(
        """
    **Incomes.** Each household's **market income** is its labor income (wage times hours)
    plus its capital income (rental rate times the machines it owns), before taxes and
    without the cash transfer. Its **disposable income** is the right-hand side of its
    budget in A.3 and A.4: income after the labor and capital taxes, plus the cash
    transfer it receives, less the lump-sum tax. Amounts are per person, in ₩ million,
    for a population of 51.7 million; levels are in ₩ trillion.

    **Inequality.** The ratios yᴴ/yᴸ and yᴹ/yᴸ compare disposable income per person, and
    Cᴴ/Cᴸ and Cᴹ/Cᴸ consumption per person. The **Gini coefficient** is computed over the
    three groups, each with its population share and all its members at the group's
    income: half the average absolute gap between two randomly chosen people, divided by
    mean income. Because everyone in a group has the same income, it misses inequality
    within each group, so it is lower than a Gini from household surveys.

    **Welfare.** Welfare is measured as a **consumption equivalent**: by what percentage
    would a household's consumption in the benchmark have to change, every year forever,
    with its hours unchanged, to make it as happy as in the economy being compared? It is
    shown as an index with the benchmark at 100. The long-run value compares the two
    steady states. The accumulated value also counts the years of adjustment: it
    discounts each year's happiness with β = 1/(1+r), adds up years 0 to 100, and holds
    year 100 forever after. "All households" is the single percentage that, applied to
    every type at once, gives the same population-weighted happiness.

    **Multipliers.** For each variable X, Section S3 gives ΔX/ΔG, the change in X per won
    of the change in government spending. The **long-run** multiplier compares the new
    steady state with the starting one; the **impact** multiplier uses year 0, when the
    change starts and capital has not moved yet. Rates, hours and other percentages
    change in percentage points per unit of G.
    """,
        """
    **소득.** 각 가계의 **시장소득**은 세전, 현금이전 제외의 노동소득(임금 곱하기 노동시간)과
    자본소득(임대료율 곱하기 소유한 기계)의 합입니다. **가처분소득**은 A.3과 A.4의 예산제약식 우변,
    즉 노동소득세와 자본소득세를 뺀 소득에 받는 현금이전을 더하고 정액세를 뺀 값입니다. 금액은 인구
    5,170만 명 기준 1인당 백만 원이며, 수준은 조 원입니다.

    **불평등.** 비율 yᴴ/yᴸ와 yᴹ/yᴸ는 1인당 가처분소득을, Cᴴ/Cᴸ와 Cᴹ/Cᴸ는 1인당 소비를 비교합니다.
    **지니계수**는 세 집단에 대해 계산하며, 각 집단은 자기 인구 비중을 갖고 구성원 모두가 집단의
    소득을 갖습니다. 무작위로 고른 두 사람 사이 소득 격차의 절댓값 평균의 절반을 평균소득으로 나눈
    값입니다. 집단 안의 모든 사람이 같은 소득을 가지므로 집단 내부의 불평등은 빠지며, 따라서 가계조사로
    구한 지니계수보다 낮습니다.

    **후생.** 후생은 **소비 등가**로 잽니다. 노동시간은 그대로 두고, 기준 경제에서 가계의 소비가
    매년 영원히 몇 % 변해야 비교 대상 경제에서만큼 행복해지는지입니다. 기준 경제를 100으로 한
    지수로 보여 줍니다. 장기 값은 두 정상상태를 비교합니다. 누적 값은 조정 기간도 셉니다. 각 해의
    행복을 β = 1/(1+r)로 할인하여 0년 차부터 100년 차까지 더하고, 그 뒤로는 100년 차를 영원히
    유지합니다. "모든 가계"는 모든 유형에 한꺼번에 적용했을 때 인구 가중 행복이 같아지는 하나의
    비율입니다.

    **승수.** S3은 각 변수 X에 대해 ΔX/ΔG, 즉 정부지출 변화 1원당 X의 변화를 보여 줍니다. **장기**
    승수는 새 정상상태를 출발 정상상태와 비교하고, **충격** 승수는 변화가 시작되어 자본이 아직
    움직이지 않은 0년 차를 씁니다. 비율, 노동시간 등 백분율 변수는 G 한 단위당 %포인트로 변합니다.
    """))
    with st.container(border=True):
        st.markdown(IN_SYMBOLS)
        st.latex(r"\text{Gini} = \frac{\sum_{i}\sum_{j}\lambda^i\lambda^j\,\lvert y^i-y^j\rvert}{2\,\bar y},"
                 r"\qquad \bar y = \sum_i \lambda^i y^i, \qquad i,j \in \{H,M,L\}")
        st.latex(r"\ln\big(C^i_A(1+\mu^i) + \phi\,G^C_A\big) + \theta_L\ln\big(1-N^i_A\big) = \bar u^i_B,")
        st.latex(r"\bar u^i_B = (1-\beta)\sum_{t=0}^{100}\beta^t u^i_t + \beta^{101}\,u^i_{100},"
                 r"\qquad \text{" + T("welfare index", "후생지수") + r"} = 100\,(1+\mu^i)")
        st.latex(r"\text{" + T("multiplier", "승수") + r"} = \frac{X_{\text{" + T("new", "새") + r"}} - X_{\text{"
                 + T("old", "옛") + r"}}}{G_{\text{" + T("new", "새") + r"}} - G_{\text{" + T("old", "옛") + r"}}}")

    st.subheader(T("A.11 Minimum wage and employers' wage-setting (items D5, D6)",
                   "A.11 최저임금과 고용주의 임금 결정 (항목 D5, D6)"))
    st.markdown(T(
        """
    By default the low-income labor market is competitive: the wage equals labor's marginal
    product, $w^L = \\theta_2 Y/N_2$, and everyone who wants to work at that wage works. Two
    optional items change this. Both are off in the default benchmark, so every result in
    A.1–A.10 is unchanged unless you use them.

    **D6. Employers in the low-income labor market, $n$** (⚙ Benchmark only; $\\infty$ =
    competitive). $n$ identical employers compete for low-income workers (Cournot). Each sees
    that hiring more raises the wage it must pay, so the wage is set below the marginal
    product. Low-income hours respond to the wage with elasticity
    $\\varepsilon = Z/(w' - Z)$, where $w'$ is the after-tax wage and
    $Z = \\theta_L\\big(m + (1+\\tau^C)\\phi G^C\\big)$ grows with non-wage income
    $m = (1-g)G^T/\\lambda^L - T$ (cash transfer less lump-sum tax). So larger cash transfers to low-income households make their labor
    supply more elastic and weaken the employers' power. The employers' profit
    $\\pi = \\theta_2 Y - w^L N_2$ is capital income: it is taxed at $\\tau^K$ and owned
    like capital (high income $1-k$, middle income $k$). $n = 1$ is pure monopsony.

    **D5. Minimum wage** (None or Introduced; when introduced, its level is a % of the
    competitive low-income wage in the default benchmark, a fixed level). It
    gives three regimes. If the floor is at or below the employers' wage, nothing changes.
    If it lies between the employers' wage and the competitive wage, employers hire every
    hour offered at the floor, so a higher floor **raises** low-income hours and output
    (only with $n < \\infty$). If it is above the competitive wage $w_c$, employers hire only
    $N_2 = \\theta_2 Y/w_{\\min}$; jobs go at random to the households who want them, a share
    $e$ is employed and works its desired hours, the rest are unemployed and live on the
    cash transfer. Then a higher floor **lowers** hours and output. Employment, and with it
    output, peaks when the floor equals the competitive wage.

    **What changes in the results.** S1 adds rows after Welfare (so rows 1–63 keep their
    numbers): the low-income employment and unemployment rates, the wage markdown
    $w^L/MPL^L$ and the employers' profit. With unemployment, the Gini coefficients use four
    groups (the unemployed are their own group), and low-income welfare averages the
    employed and the unemployed. The transition path is computed around the steady state
    in its regime; if the market would switch regime in some year (for example, the floor
    stops binding as capital adjusts), the app says so, and the path is approximate there.
    """,
        """
    기본 설정에서 저소득 노동시장은 경쟁적입니다. 임금은 노동의 한계생산물 $w^L = \\theta_2 Y/N_2$와
    같고, 그 임금에 일하려는 사람은 모두 일합니다. 선택 항목 두 개가 이를 바꿉니다. 둘 다 기본 기준
    경제에서는 꺼져 있으므로, 사용하지 않으면 A.1~A.10의 모든 결과는 그대로입니다.

    **D6. 저소득 노동시장의 고용주 수, $n$**(⚙ 기준 경제에서만 설정, $\\infty$ = 경쟁). 같은 고용주
    $n$명이 저소득 근로자를 두고 경쟁합니다(쿠르노). 각 고용주는 더 고용하면 지급할 임금이 오른다는
    것을 알기 때문에 임금을 한계생산물보다 낮게 정합니다. 저소득 가계의 노동시간은 임금에 탄력성
    $\\varepsilon = Z/(w' - Z)$로 반응합니다. 여기서 $w'$는 세후 임금이고,
    $Z = \\theta_L\\big(m + (1+\\tau^C)\\phi G^C\\big)$는 비근로소득 $m = (1-g)G^T/\\lambda^L - T$(현금이전에서 정액세를 뺀 것)와 함께
    커집니다. 따라서 저소득 가계에 대한 현금이전이 클수록 노동공급이 탄력적이 되어 고용주의 힘이
    약해집니다. 고용주의 이윤 $\\pi = \\theta_2 Y - w^L N_2$는 자본소득입니다. $\\tau^K$로 과세되며
    자본처럼 소유됩니다(고소득 $1-k$, 중간소득 $k$). $n = 1$은 순수한 수요독점입니다.

    **D5. 최저임금**(없음 또는 도입, 도입하면 그 수준은 기본 기준 경제의 경쟁 저소득 가계 임금 대비
    %로 정한 고정된 수준). 세 가지 체제가 있습니다.
    최저임금이 고용주의 임금 이하이면 아무것도 바뀌지 않습니다. 고용주의 임금과 경쟁 임금 사이이면
    고용주는 최저임금에서 제공되는 노동을 모두 고용하므로, 최저임금이 오르면 저소득 노동시간과
    산출량이 **늘어납니다**($n < \\infty$일 때만). 경쟁 임금 $w_c$보다 높으면 고용주는
    $N_2 = \\theta_2 Y/w_{\\min}$만 고용합니다. 일자리는 일하려는 가계에게 무작위로 돌아가며, 비중 $e$가
    고용되어 원하는 만큼 일하고 나머지는 실업 상태로 현금이전으로 생활합니다. 이때는 최저임금이
    오르면 노동시간과 산출량이 **줄어듭니다**. 고용과 산출량은 최저임금이 경쟁 임금과 같을 때
    가장 큽니다.

    **결과에서 바뀌는 것.** S1은 후생 뒤에 행을 추가합니다(따라서 1~63행의 번호는 그대로입니다).
    저소득 가계의 고용률과 실업률, 임금 마크다운 $w^L/MPL^L$, 고용주의 이윤입니다. 실업이 있으면
    지니계수는 네 집단(실업자가 별도의 집단)으로 계산하고, 저소득 가계의 후생은 취업자와 실업자의
    평균입니다. 이행경로는 해당 체제에 있는 정상상태를 중심으로 계산합니다. 어떤 해에 시장의
    체제가 바뀌면(예: 자본이 조정되면서 최저임금이 구속력을 잃음) 앱이 이를 알리며, 그 해들의
    경로는 근사치입니다.
    """))
    with st.container(border=True):
        st.markdown(IN_SYMBOLS)
        st.latex(r"w^L\Big(1 + \frac{1}{n\,\varepsilon}\Big) = \frac{\theta_2 Y}{N_2},"
                 r"\qquad \varepsilon = \frac{Z}{w' - Z},\qquad w' = (1 - h^L\tau^N)\,w^L")
        st.latex(r"\pi = \theta_2 Y - w^L N_2,\qquad \tau^K(\theta_K Y + \pi) = f^K G")
        st.latex(r"w_{\min} > w_c:\quad N_2 = \frac{\theta_2 Y}{w_{\min}},\qquad e = \frac{N_2}{\lambda^L N^L(w_{\min})},")
        st.latex(r"u^L = e\,u(C^L_e, N^L) + (1-e)\,u(C^L_u, 0)")

    st.subheader(T("A.12 Consumption habit (item D7)", "A.12 소비 습관 (항목 D7)"))
    st.markdown(T(
        """
    **What habit is.** People get used to the way they live. With habit, what makes a
    household happy is not consumption itself but how far it exceeds what the household is
    used to. Item D7 sets $\\eta$, the share of last year's effective consumption
    $X = C^H + \\phi G^C$ that high-income households are used to. Only the part above
    $\\eta X_{t-1}$, the **surplus**, counts. With $\\eta = 0$, the default, there is no habit
    and every result in A.1–A.11 is unchanged.

    **Why it changes behavior.** The surplus is smaller than consumption, so the same cut
    hurts more. Suppose $\\eta = 0.4$ and consumption falls from 100 to 95. The household is
    used to 40, so its surplus falls from 60 to 55. That is 8.3%, not 5%. High-income
    households, who look ahead, therefore avoid sudden changes and spread them over years.

    **What it means for the economy.** The table shows a permanent rise in $G/Y$ from 30%
    to 33% in the default benchmark, in % from the old equilibrium.

    | | $\\eta=0$, year 0 | $\\eta=0.4$, year 0 | $\\eta=0.7$, year 0 | Long run, any $\\eta$ |
    |---|---|---|---|---|
    | High-income consumption $C^H$ | −4.93 | −3.41 | −2.27 | −9.56 |
    | Total consumption $C$ | −3.03 | −2.32 | −1.75 | −6.19 |
    | Private investment $I$ | −5.56 | −6.87 | −7.39 | −5.55 |
    | Output $Y$ | −1.34 | −1.34 | −1.21 | −2.90 |

    1. **Consumption moves gradually.** It jumps less at year 0 and does more of its
       adjusting later. The jump gets smaller but does not disappear.
    2. **Investment takes the shock instead.** Capital is fixed in year 0, so output depends
       on hours, which still respond at once. Output therefore jumps almost as much as before.
       If output falls and consumption falls less, investment must fall more.
    3. **Capital falls faster.** Lower investment means less capital in the following years,
       so output is a little lower during the adjustment: −1.71% instead of −1.64% in year 2
       with $\\eta = 0.4$. Protecting today's consumption costs some of tomorrow's output.
    4. **The long run does not change.** In a steady state this year's consumption equals last
       year's, so habit gives no reason to behave differently. S1's new equilibrium and the
       long-run multipliers are the same for every $\\eta$.
    5. **Year-0 multipliers change.** In this example the consumption multiplier goes from
       −0.74 to −0.57 with $\\eta = 0.4$, the investment multiplier from −0.71 to −0.87, and
       the output multiplier stays at −0.67. A short-run multiplier depends on how
       quickly households adjust, not only on the size of the policy.
    6. **Welfare changes little.** Only the years of adjustment are valued differently, so
       the accumulated index moves slightly and the new-equilibrium index not at all.

    **Who has the habit.** Only high-income households. Middle- and low-income households
    spend all their income every year, so habit could not make their consumption smoother.
    Middle-income consumption still changes a little, because lower investment
    leaves a larger payout from their capital in year 0.

    **Which value to use.** Models of the US economy often use a habit of about 0.7 to 0.8
    per quarter. Carried over four quarters, $0.7^4 = 0.24$ and $0.8^4 = 0.41$, so about
    0.25 to 0.4 is comparable in this yearly model. The form follows Leeper, Traum and Walker
    (2017), where savers are used to past consumption that includes government goods. The
    slider stops at 0.7, because at higher values many settings give a path that
    oscillates, which the app does not solve.
    """,
        """
    **습관이란.** 사람은 자신이 살아온 방식에 익숙해집니다. 습관이 있으면 가계를 행복하게 하는 것은 소비
    자체가 아니라, 소비가 익숙한 수준을 얼마나 넘는가입니다. 항목 D7은 고소득 가계가 작년 실효 소비
    $X = C^H + \\phi G^C$ 중 얼마만큼에 익숙한지를 비율 $\\eta$로 정합니다. $\\eta X_{t-1}$을 넘는
    부분, 즉 **잉여분**만 가치가 있습니다. 기본값인 $\\eta = 0$이면 습관이 없으며 A.1~A.11의 모든 결과는
    그대로입니다.

    **행동이 바뀌는 이유.** 잉여분은 소비보다 작으므로 같은 감소라도 더 고통스럽습니다. $\\eta = 0.4$이고
    소비가 100에서 95로 줄었다고 합시다. 익숙한 수준이 40이므로 잉여분은 60에서 55로 줄어듭니다. 5%가
    아니라 8.3% 감소입니다. 그래서 앞을 내다보는 고소득 가계는 갑작스러운 변화를 피하고 여러 해에 걸쳐
    나누어 조정합니다.

    **경제적 의미.** 표는 기본 기준 경제에서 $G/Y$를 30%에서 33%로 영구적으로 올릴 때, 기존 균형 대비
    변화율(%)입니다.

    | | $\\eta=0$, 0년 차 | $\\eta=0.4$, 0년 차 | $\\eta=0.7$, 0년 차 | 장기, 모든 $\\eta$ |
    |---|---|---|---|---|
    | 고소득 가계의 소비 $C^H$ | −4.93 | −3.41 | −2.27 | −9.56 |
    | 총소비 $C$ | −3.03 | −2.32 | −1.75 | −6.19 |
    | 민간투자 $I$ | −5.56 | −6.87 | −7.39 | −5.55 |
    | 산출량 $Y$ | −1.34 | −1.34 | −1.21 | −2.90 |

    1. **소비가 점진적으로 움직입니다.** 0년 차에 덜 뛰고 나머지는 나중에 조정됩니다. 도약은 작아지지만
       사라지지는 않습니다.
    2. **투자가 충격을 대신 떠안습니다.** 0년 차에는 자본이 고정되어 있어 산출량은 노동시간에 달려 있고,
       노동시간은 여전히 즉시 반응합니다. 그래서 산출량은 이전과 거의 같은 크기로 뜁니다. 산출량이 줄었는데
       소비가 덜 줄면 투자가 더 많이 줄어야 합니다.
    3. **자본이 더 빨리 줄어듭니다.** 투자가 줄면 다음 몇 해의 자본이 줄어 조정 기간의 산출량이 조금 더
       낮아집니다. $\\eta = 0.4$이면 2년 차에 −1.64%가 아니라 −1.71%입니다. 오늘의 소비를 지키는 대가로
       내일의 산출량 일부를 잃습니다.
    4. **장기는 바뀌지 않습니다.** 정상상태에서는 올해 소비와 작년 소비가 같으므로 습관이 있어도 다르게
       행동할 이유가 없습니다. S1의 새 균형과 장기 승수는 모든 $\\eta$에서 같습니다.
    5. **0년 차 승수가 바뀝니다.** 이 예에서 $\\eta = 0.4$이면 소비 승수는 −0.74에서 −0.57로, 투자 승수는
       −0.71에서 −0.87로 바뀌고, 산출량 승수는 −0.67 그대로입니다. 단기 승수는 정책의 크기뿐 아니라 가계가
       얼마나 빨리 조정하는지에도 달려 있습니다.
    6. **후생은 거의 바뀌지 않습니다.** 조정 기간의 평가만 달라지므로 누적 지수는 조금 움직이고 새 균형
       지수는 전혀 움직이지 않습니다.

    **누구에게 습관이 있는가.** 고소득 가계에만 있습니다. 중간소득과 저소득 가계는 매년 소득을 모두 쓰므로
    습관이 있어도 소비를 더 고르게 할 수 없습니다. 다만 0년 차에 투자가 줄면 자본에서 받는 순배당이
    늘어나므로 중간소득 가계의 소비는 조금 달라집니다.

    **어떤 값을 쓸까.** 미국 경제 모형은 흔히 분기당 0.7~0.8 정도의 습관을 씁니다. 네 분기를 거치면
    $0.7^4 = 0.24$, $0.8^4 = 0.41$이므로, 연간 모형인 이 앱에서는 약 0.25~0.4가 이에 해당합니다. 형태는
    Leeper, Traum, Walker(2017)를 따르며, 그 모형에서 저축하는 가계는 정부 재화를 포함한 과거 소비에
    익숙해집니다. 슬라이더는 0.7까지입니다. 그보다 높으면 많은 설정에서 경로가 진동하는데, 앱은 그런
    경로를 풀지 않습니다.
    """))
    with st.container(border=True):
        st.markdown(IN_SYMBOLS)
        st.markdown(T(r"With $X_t = C^H_t+\phi\,G^C_t$, high-income households' happiness in year $t$ is",
                      r"$X_t = C^H_t+\phi\,G^C_t$일 때 고소득 가계의 $t$년 행복은"))
        st.latex(r"u^H_t = (1-\eta)\ln\frac{X_t-\eta X_{t-1}}{1-\eta} + \eta\ln X_{t-1} + \theta_L\ln\big(1-N^H_t\big).")
        st.markdown(T(
            r"$X_{t-1}$ is the past consumption of high-income households as a group, so no single "
            r"household counts its own choice as changing it (external habit). The factor $1-\eta$ and "
            r"the middle term make a steady state, where $X_t = X_{t-1}$, give exactly "
            r"$\ln X + \theta_L\ln(1-N^H)$, as without habit. The two rules of A.3 become",
            r"$X_{t-1}$은 고소득 가계 집단의 과거 소비이므로, 어떤 가계도 자신의 선택이 이를 바꾼다고 보지 "
            r"않습니다(외부 습관). $1-\eta$와 가운데 항은 $X_t = X_{t-1}$인 정상상태에서 습관이 없을 때와 똑같이 "
            r"$\ln X + \theta_L\ln(1-N^H)$가 되게 합니다. A.3의 두 규칙은 다음과 같이 바뀝니다."))
        st.latex(r"\mu_t = \frac{1-\eta}{(1+\tau^C_t)(X_t-\eta X_{t-1})}, \qquad "
                 r"\frac{\theta_L}{1-N^H_t} = \mu_t\,(1-\tau^N_t)\,w^H_t,")
        st.latex(r"\mu_t = \beta\,\mu_{t+1}\big[1+(1-\tau^K_{t+1})R_{t+1}-\delta\big].")
        st.markdown(T(
            r"In log-deviations from the steady state, with $x_t$ for $X_t$, $\rho_{t+1}$ for the after-tax return and $p_t$ for the consumer "
            r"price $1+\tau^C_t$, the Euler equation is",
            r"정상상태로부터의 로그편차로 쓰면, $x_t$가 $X_t$, $\rho_{t+1}$이 세후 수익률, $p_t$가 소비자가격 $1+\tau^C_t$일 때 오일러 "
            r"방정식은"))
        st.latex(r"x_t = \frac{\eta}{1+\eta}x_{t-1} + \frac{1}{1+\eta}x_{t+1} "
                 r"- \frac{1-\eta}{1+\eta}\big(\rho_{t+1} - p_{t+1} + p_t\big).")
        st.markdown(T(
            r"Consumption now also looks back, and it responds less to the after-tax return: by a factor "
            r"0.43 at $\eta=0.4$ and 0.18 at $\eta=0.7$. Last year's $X$ is a third variable in the system "
            r"of A.9, which then has two stable roots and one unstable root.",
            r"이제 소비는 과거도 돌아보며, 세후 수익률에는 덜 반응합니다. 반응은 $\eta=0.4$이면 0.43배, "
            r"$\eta=0.7$이면 0.18배입니다. 작년의 $X$는 A.9의 체계에 셋째 변수로 들어가며, 그러면 안정근 "
            r"두 개와 불안정근 하나가 있습니다."))
