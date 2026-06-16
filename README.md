# net — Spiking-Network Reservoir Computing for Market Prediction

A research framework for predicting and trading financial time series — intraday stock/ETF prices, plus synthetic signals like sine waves and Mackey–Glass — using spiking neural networks. It was the main experimental codebase for a multi-year stretch of neural-network trading research (~2013–2015).

The core idea: convert a price signal into spike trains, feed them into a recurrent **spiking-neural-network reservoir**, read out the reservoir's activity to **predict the signal a few steps ahead**, and turn those predictions into buy/sell/hold decisions. Performance is measured by simulated per-trade profit over historical data. Around this core, the project accumulated several alternative predictors and a separate options-trading sub-project.

## Approach

The pipeline is modular: a **data source** produces a signal, an **encoder** turns it into spikes, a **network** processes them and predicts the signal ahead, a **trader** converts predictions into actions, and an **interface** executes those actions against historical or live data while tracking profit. A `System` runs the loop, and a batch harness sweeps parameters across many runs. The sections below describe the main variants of each stage.

## Components

**Data sources** (`data_sources/`, base `DataSource`) — produce the price or test signal step by step:
- `DataSourceFile` — historical price/series data from files (`.mat` / `.dat` / text)
- `DataSourceRandomWalk`, `DataSourceSumOfSines` — synthetic signals (random walk; controllable sum-of-sines) for testing predictors on known dynamics
- realtime MySQL source — live data pulled from a database feed

**Encoders** (`encoders/`) — convert an analog signal into spike trains:
- `derivative_encoder` — emits a spike when the signal's slope crosses a threshold, tagged buy or sell by direction; bandwidth and pulse-rate parameters control spike density
- `vectorized_derivative_encoder` — a faster vectorized version of the same scheme

**Networks** (`networks/`, base `network` with alpha-function synapses) — the core dynamical models:
- `spiking_network` — a recurrent integrate-and-fire reservoir with multi-delay connections, normalized to a useful operating regime
- `spiking_network_readout_feedback_train_direct` / `_explore` — add trained readout units that learn to predict the future signal (the `_explore` variant adds exploration during training)
- `static_spiking_network` and `*_input_stochastic` variants — fixed (untrained) reservoirs and stochastic-input versions, used as baselines
- `SimpleSpikingNetwork` (`ssn`) — a stripped-down spiking model
- `ParallelEncoderNetwork`, `ParallelDelayedEncoderNetwork`, `CascadeParallelEncoderNetwork` (and sparse variants) — run many encoders in parallel, at multiple delays or in cascade, to feed the network multi-channel input
- `SimpleMappingNetwork` — a plain non-spiking mapping network, used as an MLP-style baseline

**Algorithms** (`algorithms/`, base `Algorithm`) — wire an encoder + network + interface into one runnable experiment:
- `net_alg_learn_predict` — the core encoder → reservoir → trained-readout next-step predictor
- `encoder_predict_alg` — predicts directly from encoder features, skipping the reservoir
- `ParallelEncoderToMLPAlgorithm`, `ParallelEncoderToSwitchingTraderAlgorithm`, `ParallelEncoderZeroCrossingAlgorithm`, `ParallelEncodersSSNAlgorithm` — feed parallel encoders into, respectively, an MLP, a switching trader, zero-crossing-interval features, or a simple spiking net
- `CBNetAlgorithm` — drives a critical-branching reservoir (companion `rl_cb_net` project)
- `CheatingAlgorithm` — an oracle baseline that peeks at the true future price, bounding the best achievable trading result

**Prediction routines** (`prediction_routines/`, base `PredictionRoutine`) — interchangeable next-step predictors:
- `EmbeddingHistoryPredictionRoutine` — delay-coordinate embedding of recent history
- `NNTrajectoryPredictRoutine` — nearest-neighbor trajectory matching (find past states within ε and see how they continued)
- `ImPredictionRoutine` — represents recent history as a 2-D delay-coordinate "image" and predicts from it
- `StaticSpikingNetPredictionRoutine`, `CbNetPredictionRoutine`, `AuNetPredictionRoutine` — predictors backed by a static spiking net, a critical-branching net, and an Echo State Network (companion `au_net`)
- `TiseanPredictionRoutine` — wraps the external TISEAN nonlinear-time-series toolkit

**Traders** (`traders/`, base `Trader`) — turn predictions into actions:
- `MLPTrader` — trades on an MLP regressor's forecast
- `SwitchingTrader` — switches between long, short, and flat based on the predicted move relative to a volatility threshold
- `SSNTrader` / `ssn_c_trader` — spiking-net-driven traders (Python and C implementations)

**Interfaces** (`interfaces/`, base `Interface`) — execute actions and track returns:
- `InterfaceHistorical` — historical backtest
- `InterfaceHistoricalABS` — backtest that models a bid/ask spread (transaction cost)
- realtime MySQL interface — live trading against a database feed

**Orchestration** — `systems/System` runs the data → algorithm → interface loop; `batch_analyses/` sweeps parameters across runs and plots comparisons; `recurrence/` explores recurrence/LSH analysis of reservoir state; and the `options_*` packages are a parallel options-trading sub-project.

## Running

Exploratory **Python 2** research code (NumPy, SciPy, Matplotlib; some experiments bridge to MATLAB/Octave via `oct2py` / `pytave` and to the external TISEAN toolkit). `run_main.py` shows the intended pattern — build a data source, an algorithm, and a trading interface, step the loop, and plot the results. A few predictors and algorithms depend on companion projects (`au_net`, an Echo State Network library; `rl_cb_net`, a critical-branching spiking net). The scripts rely on external market data and hard-coded paths, so treat them as documentation of the experiments rather than a turnkey pipeline.
