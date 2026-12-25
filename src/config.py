"""Experiment parameters (module-level constants only).

"Paper s. X" refers to the section of Lakhani & Lakhani (2026), arXiv:2612.41277.
"""

import tempfile
from pathlib import Path

# --- Paths -------------------------------------------------------------------------
CACHE_DIR = Path(tempfile.gettempdir()) / "qca_cache"  # downloaded and derived data, outside the repository
RESULTS_DIR = Path(__file__).resolve().parent.parent / "results"  # aggregate tables and static figures
SEED = 20261224  # random seed for every sampler; not specified in the paper
N_THREADS = 4  # parallel workers; computational setting

# --- Cohort and screening (experiment 1) --------------------------------------------
MIN_NET_ASSETS_USD = 100_000_000.0  # USD, paper s. 3.1
MIN_US_COMMON_SHARE = 0.80  # fraction of net assets in U.S. common stocks, paper s. 3.1
SCREEN_REPORT_START = "2022-01-01"  # first-quarter 2022 report dates, paper s. 3.1
SCREEN_REPORT_END = "2022-03-31"  # paper s. 3.1
SCREEN_WINDOW = ("2020-03", "2022-08")  # 30-month history required at the December 2022 screening; months not specified
SCREEN_DECISION_DATE = "2022-12-31"  # original screening date, paper s. 3.1
MUTUAL_FUND_TICKER_REGEX = r"^[A-Z]{4}X$"  # open-end fund share-class tickers; identification rule not specified
EXCLUDE_NAME_REGEX = (  # index, exchange-traded, variable-insurance, target-date and allocation names (paper s. 3.1); patterns not specified
    r"index|\betf\b|exchange[- ]traded|\bvip\b|variable|\bvit\b|\bvif\b|insurance trust"
    r"|target|retirement (?:date )?20\d\d|20[2-7]\d fund|allocation|balanced|lifecycle|lifestyle|lifepath"
)
MAX_PORTFOLIOS_PER_FAMILY = 12  # portfolios, paper s. 3.1

# Paper Table 19: development families and the ticker of each portfolio's selected share class.
DEVELOPMENT_ROSTER = (
    ("Allspring", "EIVAX,EKJAX,EKOAX,EVSAX,EVUAX,SCSAX,STNFX,WFDDX,WFEIX,WFSTX,WGFCX,WOFDX"),
    ("American Century", "ACFOX,AFDIX,ANONX,ASQIX,ASVIX,BEQGX,BIGRX,BULIX,REACX,TWCIX,TWCUX,TWHIX"),
    ("Ariel", "CAAPX"),
    ("Calvert", "CCAFX,CCVAX,CSIEX"),
    ("DWS", "DCUAX,DESRX,KDHAX,KTCIX,RRRAX,SDGAX,SGGAX,SSDIX,SUHAX,SUWAX"),
    ("Dimensional", "DFEOX,DFFVX,DFQTX,DFREX,DFSCX,DFSTX,DFSVX,DFUSX,DFVEX,DURPX"),
    ("Dodge & Cox", "DODGX"),
    ("Franklin Templeton", "FCEUX,FKDNX,FRDAX,FREEX,FRSGX,FSGRX,FVRMX,PMVAX,PNOPX,PNSAX,POGAX,PSLAX"),
    ("Hartford", "HFMCX,HGHAX,HGOAX,HIASX,HIMCX,HMVAX,HQIAX,HSLAX,HSMAX,HSTAX,SCUVX,SMDVX"),
    ("Invesco", "ACGIX,ACSTX,GGHCX,GTSAX,IARAX,IAUTX,LCEAX,MLPEX,MLPRX,OSPPX,SPMHX,VADCX"),
    ("JPMorgan", "HLIEX,JDESX,JDSCX,JMVSX,JPDEX,JPFAX,JSCSX,JUEAX,SEEGX,VGIIX,VSEIX,VSNGX"),
    ("Lord Abbett", "LAFFX,LAGWX,LAMAX,LAMGX,LAVLX,LCFLX,LDFVX,LFVAX,LGLAX,LMGAX,LRSCX,LVOAX"),
    ("Neuberger Berman", "NBGNX,NBHAX,NBMIX,NBRIX,NBSRX,NGUAX,NMANX,NMUAX,NPRTX"),
    ("Schwab", "LGILX,SWANX,SWDSX,SWHFX,SWLSX,SWSCX"),
    ("T. Rowe Price", "OTCFX,PRDSX,PREFX,PRMTX,PRWAX,RPMGX,TILCX,TPLGX,TQSMX,TRBCX,TRSSX,TRVLX"),
    ("Victory / USAA", "GPAFX,MAIMX,MAISX,MGOAX,MNNAX,RSDGX,RSPFX,SSGSX,USAAX,USISX,USSCX,VETAX"),
)
# Paper Table 19: held-out families.
HELD_OUT_ROSTER = (
    ("AB", "ABASX,ABVAX,ADGAX,AGRFX,APGAX,AUIAX,AUUYX,CABDX,CHCLX,QUASX,SCAVX,WPSGX"),
    ("Baron", "BARAX,BDFFX,BFGFX,BFTHX,BGRFX,BIOPX,BPTRX,BREFX,BRIFX,BSCFX"),
    ("BlackRock", "BDSIX,CMGIX,CMVIX,PSGIX,SHSSX,STSEX"),
    ("Columbia", "CMUAX,CREAX,CSMIX,CZMSX,CZMVX,INDZX,INUTX,LBSAX,NMIAX,RDLAX,SHGTX,SLMCX"),
    ("Fidelity", "FAGAX,FBCGX,FBSOX,FGKFX,FIFNX,FMFMX,FSBDX,FSELX,FSMVX,FSSFX,FSTCX,FTQGX"),
    ("Goldman Sachs", "GCRIX,GCSIX,GCTIX,GITIX,GREIX,GSATX,GSELX,GSLIX,GSMCX,GSPIX,GSSIX,MMSMX"),
    ("Janus Henderson", "JAAGX,JAENX,JAGIX,JAGRX,JAGTX,JAMRX,JAMVX,JAVTX,JGLTX,JMIVX,JSVAX,JVSAX"),
    ("MFS", "BMSFX,BRSDX,BRUDX,BRWAX,MFEGX,MFRFX,MITTX,MRGAX,MUEAX,MVCAX,NDVAX,OTCAX"),
    ("Macquarie", "DCCAX,DDVAX,DEVLX,DFCIX,DSGDX,FGIPX,FIUSX,FIUTX,FRCEX"),
    ("Natixis", "NEFJX,NEFSX,VNSAX,VNVAX"),
    ("Nuveen / TIAA", "EMGRX,FFEIX,FREAX,FRSLX,FSCAX,NELAX,NSBAX,TIGRX,TIMVX,TLGQX,TLGWX,TPWCX"),
    ("PGIM", "PJEAX,PTMAX,SPRAX,SUVAX"),
    ("Parnassus", "PARMX,PARNX,PARWX,PRBLX"),
    ("Pioneer", "CVFCX,PCGRX,PEQIX,PGOFX,PIGFX,PIMAX,PINDX,PIODX,PIOTX"),
    ("Principal", "CMNWX,PCRSX,PEDGX,PESAX,PHASX,PJARX,PMDAX,PMPRX,PMSBX,PNASX,PRAEX,PSABX"),
    ("SEI", "CAVAX,SCPAX,SECAX,SEHAX,SETAX,SLPAX,SMVIX,SPGIX,SPWIX,STMSX,SVYAX,TMLCX"),
    ("Vanguard", "VASIX,VASVX,VDIGX,VGSTX,VHCOX,VMGRX,VMNFX,VPCCX,VPMCX,VSEQX,VTCLX,VTMSX"),
    ("Virtus", "AZBAX,PCVAX,PKSAX,PNBAX,PSGAX,PSTAX,RMDAX,SAGAX,SASVX,STCIX,SVIIX,VKSAX"),
)

# --- Return windows and decision dates (paper s. 3.1 and s. 5, Table 12) ------------
DECISION_DATE_2024 = "2024-12-31"  # first decision date
DECISION_DATE_2025 = "2025-12-31"  # second decision date
WINDOW_2024 = ("2022-03", "2024-08")  # first and last return month, 30 months
WINDOW_2025 = ("2023-03", "2025-08")  # 30 months
FIT_WINDOW_2024 = ("2020-03", "2022-02")  # 24 months, historical regression fit
FIT_WINDOW_2025 = ("2020-03", "2023-02")  # 36 months, historical regression fit
PUBLIC_LAG_DAYS = 60  # minimum calendar days between period end and decision date, paper footnote 4
PM_WINDOWS = (  # (name, return window, decision date) of the four PM fits, paper s. 4.1.1 and s. 5
    ("eval_2024", WINDOW_2024, DECISION_DATE_2024),
    ("eval_2025", WINDOW_2025, DECISION_DATE_2025),
    ("fit_2024", FIT_WINDOW_2024, DECISION_DATE_2024),
    ("fit_2025", FIT_WINDOW_2025, DECISION_DATE_2025),
)

# --- Benchmark ETFs (paper Table 1) -------------------------------------------------
ETF_TICKERS = (
    "IWF", "IWD", "IWP", "IWS", "IWO", "IWN", "BIL", "IXUS", "QQQ", "VNQ",
    "XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY", "SOXX",
)
# "dataloader": adjusted month-end closes; "nport": monthly total returns reported in SEC Form N-PORT.
ETF_RETURN_SOURCE = "nport"
ETF_PRICE_START = "2020-02-01"  # first daily bar, so that March 2020 has a previous month-end
ETF_PRICE_END = "2025-08-31"  # last month of the return windows
SOXX_NPORT_WINDOWS = (("2022-03", "2024-08"),)  # windows taking SOXX from N-PORT, paper s. 3.1
QQQ_PROXY_TICKERS = ("QQQM", "USNQX")  # N-PORT filers tracking the Nasdaq-100, used in this order

# --- Holdings and overlap (paper s. 3.5 and s. 3.1.1) -------------------------------
SIZE_ETF_LARGE = "IWB"  # Russell 1000 members outside the Russell Midcap ETF are "large"; ETFs not named in the paper
SIZE_ETF_MID = "IWR"  # Russell Midcap; not named in the paper
SIZE_ETF_SMALL = "IWM"  # Russell 2000; not named in the paper
MIN_COVERAGE = 0.80  # minimum share of long common-stock value with usable labels, paper s. 3.5
EVAL_QUARTERS = ("2025Q1", "2025Q2", "2026Q1")  # later holdings quarters, paper Table 2
EVALUATIONS = (("2025Q1", "eval_2024"), ("2025Q2", "eval_2024"), ("2026Q1", "eval_2025"))  # (quarter, PM window)
FIT_HOLDINGS_DATES = ("2022-03-31", "2023-03-31")  # regression outcome dates, paper Table 12
FIT_FILING_WINDOWS = {  # first and last filing date of the fitting reports, paper s. 5
    "2022-03-31": ("2022-05-23", "2022-05-31"),
    "2023-03-31": ("2023-05-22", "2023-05-26"),
}
# Fitting-set sensitivity of the Dec. 2025 regression: dropping these funds gives the paper's 1,097 pairs.
FIT_SENSITIVITY_FAMILY = "T. Rowe Price"  # family left out; the paper does not specify which reports are absent
FIT_SENSITIVITY_TICKER = "JPFAX"  # one further fund left out; not specified in the paper
RETURN_DATA_QUARTERS = tuple(  # N-PORT data-set quarters (by filing date) providing monthly returns
    f"{year}q{quarter}" for year in range(2020, 2026) for quarter in range(1, 5) if (year, quarter) >= (2020, 2)
)
HOLDINGS_DATA_QUARTERS = (  # N-PORT data-set quarters with the holdings reports used
    "2022q2", "2023q2", "2024q4", "2025q1", "2025q2", "2025q3", "2025q4", "2026q1", "2026q2",
)
SCREEN_DATA_QUARTERS = ("2022q1", "2022q2")  # data sets holding first-quarter 2022 reports
SCREEN_RETURN_QUARTERS = tuple(q for q in RETURN_DATA_QUARTERS if q <= "2022q4")

# --- PM model (experiment 2, paper s. 1-2 and s. 4.1.1) ------------------------------
K_GRID = tuple(range(2, 16))  # candidate numbers of latent return patterns, paper s. 4.1.1
N_CHAINS = 4  # MCMC chains, paper s. 2.2
N_ITERATIONS = 20_000  # iterations per chain, paper s. 2.2
N_BURN_IN = 10_000  # discarded iterations per chain, paper s. 2.2
THIN = 50  # keep every THIN-th draw, paper s. 2.2
PRIOR_A_SHAPE = 2.0  # a_k ~ Gamma(shape, rate), paper s. 2.2
PRIOR_A_RATE = 1.0  # paper s. 2.2
PRIOR_LOG_RHO_SD = 0.75  # log rho_k ~ N(0, sd^2), paper s. 2.2
PRIOR_Q_SHAPE = 2.0  # q_i ~ Gamma(shape, rate), paper s. 2.2
PRIOR_Q_RATE = 2.0  # paper s. 2.2
PRIOR_BETA_SD = 5.0  # beta_kd ~ N(0, sd^2), paper s. 2.2
STEP_LOG_GAMMA = 0.3  # initial random-walk s.d. of the latent log-gamma variables; not specified
STEP_LOG_A = 0.2  # initial random-walk s.d. of log a_k; not specified
STEP_LOG_RHO = 0.1  # initial random-walk s.d. of log rho_k; not specified
TARGET_ACCEPTANCE = 0.35  # burn-in step-size adaptation target; not specified
INIT_STARTS = 3  # random starts of the least-squares initialisation of each chain; not specified
INIT_ITERATIONS = 300  # alternating least-squares iterations per start; not specified
WAIC_SAMPLES = 400  # importance samples per fund and draw for the membership-marginal likelihood; not specified
WAIC_PRIOR_FRACTION = 0.1  # share of samples from the Dirichlet(a) prior (defensive mixture); not specified
WAIC_KERNELS = 40  # posterior latent vectors of each fund used as proposal kernels; not specified
WAIC_CONCENTRATIONS = (10.0, 40.0, 160.0)  # kernel concentrations, assigned cyclically; not specified
WAIC_REPLICATE_EVERY = 20  # every n-th draw is estimated twice to measure importance-sampling noise; not specified

# --- Held-out membership sampler (experiment 4, paper s. 3.4) ------------------------
HELDOUT_DRAWS_PER_CHAIN = 75  # evenly spaced development draws per chain (S = 300), paper s. 3.4
HELDOUT_M = 8  # retained membership draws per fund and development draw, paper s. 3.4
HELDOUT_BURN_IN = 1000  # Metropolis sweeps before the first retained draw; not specified
HELDOUT_THIN = 100  # sweeps between retained draws; not specified
HELDOUT_STEP = 0.5  # initial random-walk s.d. in log-gamma coordinates; not specified

# --- Peer evaluation (experiments 5-7, paper s. 4) -----------------------------------
TOP_X = (3, 5, 10)  # shortlist sizes, paper s. 4.1.2
TIE_DECIMALS = 10  # scores and overlaps equal to this many decimals are ties; not specified

# --- Forecasting (experiments 8-9, paper s. 5 and Appendix E) ------------------------
SPLINE_KNOTS = 4  # equally spaced knots over the fitting range of each score, paper Appendix E.1
SPLINE_DEGREE = 2  # quadratic splines, paper Appendix E.1
RIDGE_PENALTY = 0.01  # penalty on the squared spline coefficients (intercept free), paper Appendix E.1

# --- Concentration (experiment 10, paper Appendix D) ---------------------------------
ALLOCATIONS = (0.25, 0.50, 0.75)  # focal fund's share of the two-fund portfolio, paper Appendix D.1
