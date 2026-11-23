# SentinelSpread: Complete End-to-End Technical Master Guide

> **Project Name:** SentinelSpread: Spread-Spectrum Covert Communication System & Detector Suite  
> **Repository:** [gaganrasineni08/SentinelSpread](https://github.com/gaganrasineni08/SentinelSpread)  
> **Target Audience:** Review Committee, Technical Evaluators, Viva Defense  
> **Quick Start Helper:** `./run.sh start` | `./run.sh test` | `./run.sh demo-audio`

---

## Table of Contents
1. [Executive Summary & Problem Statement](#1-executive-summary--problem-statement)
2. [Theoretical & Mathematical Foundations](#2-theoretical--mathematical-foundations)
   - [2.1 Shannon-Hartley Theorem & Negative SNR Transmission](#21-shannon-hartley-theorem--negative-snr-transmission)
   - [2.2 Direct Sequence Spread Spectrum (DSSS) & Processing Gain](#22-direct-sequence-spread-spectrum-dsss--processing-gain)
   - [2.3 Linear Feedback Shift Registers (LFSR) & Maximal Length Sequences](#23-linear-feedback-shift-registers-lfsr--maximal-length-sequences)
   - [2.4 Pulse Shaping & Nyquist ISI-Free Filtering (RRC)](#24-pulse-shaping--nyquist-isi-free-filtering-rrc)
   - [2.5 Digital Modulation & Theoretical Bit Error Rate](#25-digital-modulation--theoretical-bit-error-rate)
3. [End-to-End Architectural Data Flow](#3-end-to-end-architectural-data-flow)
4. [Deep Dive: The 5 Engineering Stages](#4-deep-dive-the-5-engineering-stages)
   - [4.1 Stage 1: Input Tagging & Hybrid Cryptography](#41-stage-1-input-tagging--hybrid-cryptography)
   - [4.2 Stage 2: Baseband Modulation, Pulse Shaping & AWGN Channel](#42-stage-2-baseband-modulation-pulse-shaping--awgn-channel)
   - [4.3 Stage 3: DSSS Spreading & Correlator Despreading](#43-stage-3-dsss-spreading--correlator-despreading)
   - [4.4 Stage 4: GNU Radio Software SDR & The Dual Receiver Architecture](#44-stage-4-gnu-radio-software-sdr--the-dual-receiver-architecture)
   - [4.5 Stage 5: Passive Adversarial Detectors & Dynamic Hardening Countermeasures](#45-stage-5-passive-adversarial-detectors--dynamic-hardening-countermeasures)
5. [The Web Application & 20-Tool Workbench Architecture](#5-the-web-application--20-tool-workbench-architecture)
   - [5.1 Full-Stack Design (FastAPI + Three.js)](#51-full-stack-design-fastapi--threejs)
   - [5.2 Password-Protected LSB Image Steganography (Engineered Feature)](#52-password-protected-lsb-image-steganography-engineered-feature)
   - [5.3 Audio Steganography & DCT Watermarking](#53-audio-steganography--dct-watermarking)
   - [5.4 Educational RSA & Primality Engine](#54-educational-rsa--primality-engine)
6. [Codebase Directory & File-by-File Guide](#6-codebase-directory--file-by-file-guide)
7. [Step-by-Step Message Trace (From Text to Air to Text)](#7-step-by-step-message-trace-from-text-to-air-to-text)
8. [Comprehensive Viva & Review Defense Q&A](#8-comprehensive-viva--review-defense-qa)

---

## 1. Executive Summary & Problem Statement

### The Problem
Traditional secure communication relies solely on **cryptography** (e.g., standard AES, TLS, RSA). While cryptography conceals the *meaning* of a transmission, it leaves the transmission's *presence* completely exposed:
1. An eavesdropper or electronic intelligence (ELINT) sensor monitoring radio frequencies detects power spikes above the thermal noise floor.
2. The observer can classify modulation types, record carrier frequencies, calculate traffic metadata, and physically geolocate the transmitter.
3. In hostile, restricted, or censorship environments, the mere act of transmitting encrypted data attracts scrutiny or targeted jamming.

### The SentinelSpread Solution
**SentinelSpread** achieves **Low Probability of Intercept (LPI)** and **Low Probability of Detection (LPD)** by combining two layers of defense:
1. **Cryptographic Confidentiality & Integrity:** Every payload is encapsulated in authenticated **AES-256-GCM** with an ephemeral key wrapped in **RSA-2048-OAEP**.
2. **Electromagnetic Camouflage (DSSS):** Direct Sequence Spread Spectrum multiplies the narrowband digital symbols by a high-rate pseudo-random noise (PN) sequence. This spreads the transmission power over a bandwidth $16\times$ to $128\times$ wider than the message bandwidth. The signal's power spectral density (PSD) drops **below the background thermal noise floor** ($SNR < 0\text{ dB}$, down to $-15\text{ dB}$).
3. **Dual-Receiver Innovation:** A classic receiver synchronizes carrier and timing on raw chips and fails when SNR drops below $+4\text{ dB}$. SentinelSpread implements a novel **despread-first receiver** that applies the processing gain *before* phase tracking, unlocking error-free recovery at $-15\text{ dB}$.
4. **Adversarial Interception & Hardening:** An independent detector suite models a passive interceptor using Radiometer Energy, Wiener Entropy, Kurtosis, Carrier-Squaring, and Random Forest ML. In response, SentinelSpread deploys **FHSS hopping**, **Hamming(7,4) FEC**, and **Adaptive Power Policies** to systematically blind the detectors.
5. **Multi-Carrier Steganography Workbench:** In addition to RF SDR, the platform incorporates a full web platform serving 20 cryptographic and steganographic tools (including password-authenticated image LSB and audio PCM16 stego).

---

## 2. Theoretical & Mathematical Foundations

### 2.1 Shannon-Hartley Theorem & Negative SNR Transmission
Claude Shannon's Channel Capacity theorem states:
$$C = B \log_2 \left(1 + \frac{S}{N}\right)$$

Where:
- $C$ = Channel capacity (error-free bits per second)
- $B$ = Channel transmission bandwidth (Hz)
- $\frac{S}{N}$ = Signal-to-Noise Ratio (linear power ratio)

If signal power is less than noise power ($S < N \implies \frac{S}{N} < 1$, i.e. negative SNR in decibels):
Using the approximation $\ln(1 + x) \approx x$ for small $x$:
$$C \approx B \cdot \frac{S}{N \cdot \ln 2} \approx 1.442 \cdot B \cdot \frac{S}{N}$$

**The Core Insight:** Even if the Signal-to-Noise Ratio is severely negative ($S \ll N$), we can achieve any required channel capacity $C$ by expanding the transmission bandwidth $B$ proportionally! SentinelSpread exploits this fundamental law of physics.

---

### 2.2 Direct Sequence Spread Spectrum (DSSS) & Processing Gain
Let the data symbol period be $T_s$ and the spread-spectrum chip period be $T_c$, where $T_c \ll T_s$.
The **Spreading Factor (SF)** is the ratio of chips per data symbol:
$$SF = \frac{T_s}{T_c} = \frac{B_{ss}}{B_{data}}$$

The theoretical **Processing Gain ($G_p$)** in decibels is:
$$G_p = 10 \log_{10}(SF) = 10 \log_{10}\left(\frac{B_{ss}}{B_{data}}\right)$$

At the receiver, correlating the incoming wideband signal with an identical, time-synchronized PN code despreads the desired signal while leaving background noise and interference uncorrelated:
$$\left(\frac{S}{N}\right)_{out} = \left(\frac{S}{N}\right)_{in} + G_p \text{ (in dB)}$$

| Spreading Factor (SF) | Bandwidth Expansion | Theoretical Processing Gain ($G_p$) | Empirically Measured $G_p$ | Measurement Error |
|---|---|---|---|---|
| **16** | $16\times$ | $12.04\text{ dB}$ | $11.97\text{ dB}$ | $-0.07\text{ dB}$ |
| **32** | $32\times$ | $15.05\text{ dB}$ | $15.04\text{ dB}$ | $-0.01\text{ dB}$ |
| **64** | $64\times$ | $18.06\text{ dB}$ | $18.07\text{ dB}$ | $+0.01\text{ dB}$ |
| **128** | $128\times$ | $21.07\text{ dB}$ | $21.07\text{ dB}$ | **$0.00\text{ dB}$** |

---

### 2.3 Linear Feedback Shift Registers (LFSR) & Maximal Length Sequences
PN sequences in SentinelSpread are generated using primitive polynomials over Galois Field $GF(2)$.
An $n$-stage LFSR produces a periodic sequence of length:
$$L = 2^n - 1$$

Properties of $m$-sequences utilized in SentinelSpread:
1. **Balance Property:** Number of ones is $2^{n-1}$, number of zeros is $2^{n-1} - 1$ (differ by exactly 1).
2. **Run Property:** Half the runs are of length 1, a quarter of length 2, an eighth of length 3, etc.
3. **Ideal Autocorrelation Property:**
   $$R_c(\tau) = \begin{cases} 1 & \text{if } \tau = 0 \pmod L \\ -\frac{1}{L} & \text{if } \tau \neq 0 \pmod L \end{cases}$$
Because $R_c(\tau) \approx 0$ for all non-zero offsets $\tau$, sliding cross-correlation produces a sharp Kronecker delta peak, enabling sub-chip receiver synchronization.

---

### 2.4 Pulse Shaping & Nyquist ISI-Free Filtering (RRC)
To prevent rectangular chip transitions from consuming infinite bandwidth (sinc spectrum) and causing adjacent-channel interference, SentinelSpread shapes chips using a **Root-Raised Cosine (RRC)** filter.

The frequency response of an RRC filter is:
$$H_{RRC}(f) = \begin{cases} 
\sqrt{T} & 0 \le |f| \le \frac{1-\alpha}{2T} \\
\sqrt{\frac{T}{2} \left[ 1 + \cos\left( \frac{\pi T}{\alpha} \left( |f| - \frac{1-\alpha}{2T} \right) \right) \right]} & \frac{1-\alpha}{2T} \le |f| \le \frac{1+\alpha}{2T} \\
0 & |f| > \frac{1+\alpha}{2T}
\end{cases}$$

- **Excess Bandwidth (Roll-off):** $\alpha = 0.35$
- **Samples Per Symbol ($sps$):** $4$ samples/chip
- **Filter Span:** $10$ symbol periods ($N = 41$ symmetric taps)
- **Cascaded Matched Filtering:** The transmitter filter $H_{RRC}(f)$ cascaded with the receiver matched filter $H_{RRC}^*(f)$ produces a full Raised Cosine filter $H_{RC}(f) = |H_{RRC}(f)|^2$, eliminating Inter-Symbol Interference (ISI) at sample instants while maximizing output SNR.

---

### 2.5 Digital Modulation & Theoretical Bit Error Rate
The pipeline supports BPSK and Gray-coded QPSK.
For BPSK modulation over Additive White Gaussian Noise (AWGN), theoretical bit error probability is given by the Gaussian Q-function:
$$P_b = Q\left(\sqrt{\frac{2E_b}{N_0}}\right) = \frac{1}{2} \text{erfc}\left(\sqrt{\frac{E_b}{N_0}}\right)$$

Where $\frac{E_b}{N_0}$ is energy per bit to noise spectral density ratio.
Gray-coded QPSK transmits 2 bits per symbol ($k=2$) at equal $E_b/N_0$, achieving the identical theoretical BER waterfall curve while consuming half the spectral bandwidth.

---

## 3. End-to-End Architectural Data Flow

```mermaid
sequenceDiagram
    autonumber
    actor Alice as Transmitter (TX)
    participant Crypto as Crypto Engine
    participant DSSS as DSSS Spreader
    participant Modem as Baseband RRC
    participant Channel as AWGN / SDR Channel
    participant RXSync as Acquisition & Sync
    participant Despread as Correlator Despreader
    actor Bob as Receiver (RX)

    Alice->>Crypto: Plaintext Payload + Receiver Public Key
    Note over Crypto: 1. Generate 256-bit AES session key<br/>2. Seal payload with AES-256-GCM<br/>3. Wrap AES key with RSA-2048-OAEP
    Crypto->>DSSS: Serialized CryptoBundle (331+ bytes)
    Note over DSSS: 1. Generate PN Sequence (m-sequence)<br/>2. Multiply each bit symbol by SF chips<br/>3. Prepend 255-chip Barker/M-preamble
    DSSS->>Modem: Chip Stream (BPSK mapped)
    Note over Modem: RRC Interpolation Filter (sps=4, alpha=0.35)
    Modem->>Channel: Transmit Shaped IQ Stream
    Note over Channel: AWGN Noise Added (SNR = -8 dB to -15 dB)<br/>Carrier Frequency Offset Delta-f added
    Channel->>RXSync: Noisy Complex IQ Samples
    Note over RXSync: Preamble Cross-Correlation Detection<br/>Burst Frame Boundary Lock
    RXSync->>Despread: Synchronized Chip Stream
    Note over Despread: Correlate with Bob's local PN code<br/>Injects Processing Gain Gp (+12 to +21 dB)
    Despread->>Bob: Costas Loop Phase Tracking & Demapping
    Note over Bob: 1. Unwrap AES key with RSA Private Key<br/>2. Verify AES-GCM 128-bit authentication tag<br/>3. Extract Verified Plaintext
```

---

## 4. Deep Dive: The 5 Engineering Stages

### 4.1 Stage 1: Input Tagging & Hybrid Cryptography

#### Header Specification (`sentinelspread/input/header.py`)
To prevent framing ambiguity, the payload is prefixed with a 16-byte packed binary header (`>4sBBII`):
- `magic`: `b"SSPD"` (4 bytes identifying SentinelSpread packet)
- `version`: `0x01` (1 byte protocol version)
- `payload_type`: `0x01` (`TEXT`), `0x02` (`AUDIO`), `0x03` (`BINARY`)
- `original_length`: 4-byte unsigned integer indicating original byte size
- `reserved`: 4 bytes reserved for forward error flags

#### Cryptographic Architecture (`sentinelspread/crypto/`)
SentinelSpread implements **Hybrid Cryptography**:
1. **Asymmetric Key Exchange (RSA-2048-OAEP):**
   - Public/Private keypair generated with $e=65537$.
   - Uses Optimal Asymmetric Encryption Padding (OAEP) with SHA-256 and MGF1 to protect against Coppersmith and Bleichenbacher padding oracle attacks.
2. **Symmetric Authenticated Session Encryption (AES-256-GCM):**
   - For every burst, a fresh, cryptographically secure 256-bit AES key is generated via OS CSPRNG.
   - Galois/Counter Mode (GCM) encrypts the header-tagged payload with a 96-bit random nonce.
   - Produces a 128-bit authentication tag $T$.
3. **CryptoBundle Packing:**
   All cryptographic parameters are serialized into a binary stream:
   `[2B key_len | 1B nonce_len | 1B tag_len | wrapped_key (256B) | nonce (12B) | tag (16B) | ciphertext]`
   Total overhead = $306\text{ bytes} + \text{payload length}$.

> **Critical Security Feature:** Unlike CBC or CTR modes which silently output garbage upon corruption, **AES-GCM is an AEAD mode**. If even one single bit in the 306+ byte crypto bundle is altered by noise or an active jammer, authentication tag verification fails immediately, guaranteeing zero silent corruptions.

---

### 4.2 Stage 2: Baseband Modulation, Pulse Shaping & AWGN Channel

#### Constellation Mapping (`sentinelspread/modem/mapper.py`)
- **BPSK:** Bit $0 \to -1.0$, Bit $1 \to +1.0$ (Normalized symbol energy $E_s = 1.0$).
- **QPSK:** Gray-coded quadrant mapping:
  $$\begin{aligned}
  00 &\to \frac{+1 + j}{\sqrt{2}}, & 01 &\to \frac{-1 + j}{\sqrt{2}} \\
  11 &\to \frac{-1 - j}{\sqrt{2}}, & 10 &\to \frac{+1 - j}{\sqrt{2}}
  \end{aligned}$$

#### Matched Filtering (`sentinelspread/modem/rrc.py`)
- Filter impulse response $h[n]$ is energy-normalized: $\sum_{n} h[n]^2 = 1.0$.
- Prevents spectral regrowth and confines $99.9\%$ of signal power within bandwidth:
  $$B = \frac{1 + \alpha}{T_c}$$

#### AWGN Channel Simulation (`sentinelspread/channel/awgn.py`)
Calibrated channel model injects complex Gaussian noise:
$$w[n] \sim \mathcal{CN}\left(0, \sigma^2\right)$$
where $\sigma = \sqrt{\frac{P_{\text{sig}}}{10^{\text{SNR}_{\text{dB}}/10}}}$.
Also supports frequency offsets:
$$r[n] = s[n] e^{j (2\pi \Delta f \cdot n + \theta_0)} + w[n]$$

---

### 4.3 Stage 3: DSSS Spreading & Correlator Despreading

#### Spreader Architecture (`sentinelspread/dsss/spreader.py`)
- Takes baseband symbols $d[k] \in \{-1, +1\}$ and multiplies each by a synchronized PN sequence $p[n] \in \{-1, +1\}$ of length $SF$:
  $$c[k \cdot SF + m] = d[k] \cdot p[m], \quad m \in \{0, 1, \dots, SF-1\}$$
- Appends a 255-chip maximal-length sequence preamble for receiver frame synchronization.

#### Correlator Receiver (`sentinelspread/dsss/correlator.py`)
The despreader correlates the incoming chip stream $y[n]$ with the stored reference code $p[m]$:
$$\hat{d}[k] = \text{sign}\left( \frac{1}{SF} \sum_{m=0}^{SF-1} y[k \cdot SF + m] \cdot p[m] \right)$$
If $y[n] = d[k] \cdot p[m] + w[n]$:
$$\frac{1}{SF} \sum_{m=0}^{SF-1} \left(d[k] p^2[m] + w[m] p[m]\right) = d[k] + \frac{1}{SF} \sum_{m=0}^{SF-1} w[m] p[m]$$
Since $p^2[m] = 1$, the desired signal retains full unit amplitude, while noise variance is reduced by $\frac{1}{SF}$, yielding the theoretical processing gain $G_p = 10 \log_{10}(SF)$.

---

### 4.4 Stage 4: GNU Radio Software SDR & The Dual Receiver Architecture

Stage 4 integrates the Python pipeline into a high-rate GNU Radio 3.10 flowgraph (`sentinelspread/gnuradio/`):
- Embedded Python Source (`crypto_dsss_tx`): Cryptography + Spreading.
- GNU Radio C++ Blocks: RRC Interpolation filter, Mueller & Müller timing sync, 2nd-order Costas loop.
- Embedded Python Sink (`dsss_crypto_rx`): Sliding correlator, despreader, AES-GCM decryption.

#### The Architectural Breakthrough: Two Receiver Topologies

```
A. Classic Receiver Chain:
   Raw IQ ---> [ M&M Symbol Sync ] ---> [ Costas Loop ] ---> [ Despreader ] ---> Decrypt
   (Operates before Processing Gain: FAILS at SNR < +4.4 dB)

B. Despread-First Receiver Chain (SentinelSpread Innovation):
   Raw IQ ---> [ Preamble Cross-Corr ] ---> [ DESPREADER ] ---> [ Phase Tracking ] ---> Decrypt
   (Applies Processing Gain Gp FIRST: SUCCEEDS at SNR down to -15.0 dB)
```

1. **Why the Classic Chain Fails in Covert Links:**
   Symbol synchronizers and Costas loops require a clean constellation to detect zero-crossings and phase error. When $SNR < 0\text{ dB}$, noise completely drowns out constellation points. The phase detector outputs purely random uniform noise, causing the Costas loop to slip cycles and drop lock. It can never reach the despreader.
2. **How SentinelSpread's Despread-First Chain Succeeds:**
   The despread-first receiver performs non-coherent sliding cross-correlation over the known preamble to locate the burst boundary. It then immediately applies the PN correlator, **boosting SNR by up to $+21\text{ dB}$ before handing the signal to carrier tracking**. The Costas loop operates on high-SNR despread symbols, maintaining flawless lock even when the raw channel is $-15\text{ dB}$.

---

### 4.5 Stage 5: Passive Adversarial Detectors & Dynamic Hardening Countermeasures

Stage 5 models a hostile electronic surveillance observer attempting to detect the covert signal without knowledge of the PN sequence or crypto keys (`sentinelspread/detector/`):

#### The 6 Adversarial Detectors
1. **Energy Radiometer (`energy`):**
   Computes mean received power over window $N$:
   $$T_{\text{energy}} = \frac{1}{N} \sum_{n=0}^{N-1} |x[n]|^2$$
   - *Limitation (The SNR Wall):* Real receivers experience $\pm 0.5\text{ dB}$ noise floor uncertainty due to thermal drift and AGC variations. Once signal power is lower than this uncertainty band (e.g. $SNR < -12\text{ dB}$), detection probability collapses to random guessing ($21\%$).
2. **Spectral Flatness / Wiener Entropy (`flatness`):**
   Ratio of geometric mean to arithmetic mean of power spectral density:
   $$\Xi = \frac{\exp\left(\frac{1}{M}\sum_{k=0}^{M-1} \ln S[k]\right)}{\frac{1}{M}\sum_{k=0}^{M-1} S[k]}$$
   - *DSSS Defense:* Plain DSSS spreads energy uniformly across the observed band. Measured detection rate is **$0\%$ at all SNR levels**—the spectrum is as flat as thermal noise!
3. **Kurtosis Detector (`kurtosis`):**
   Measures excess 4th moment:
   $$\kappa = \frac{\mathbb{E}[|x|^4]}{\left(\mathbb{E}[|x|^2]\right)^2} - 2$$
   Detects non-Gaussianity of digital constellations. Drops to $0\%$ below $-12\text{ dB}$.
4. **Carrier-Squaring Detector (`squaring`):**
   Computes spectrum of $y[n] = x^2[n]$. Since BPSK symbols are $\pm 1$, squaring eliminates the data modulation:
   $$\left(d[n] \cos(2\pi f_c n)\right)^2 = \frac{1}{2} + \frac{1}{2}\cos(4\pi f_c n)$$
   Exposes a discrete carrier harmonic at $2f_c$ that easily rises above noise, catching plain DSSS $100\%$ of the time down to $-12\text{ dB}$.
5. **Cyclostationary Autocorrelation Detector (`autocorrelation`):**
   Searches for non-zero lag peaks caused by repeating chip duration $T_c$.
6. **Machine Learning Classifier (`ml`):**
   Trains a Random Forest ensemble across all 5 extracted statistical features.

#### The Hardening Countermeasures (`sentinelspread/harden/`)
To neutralize the squaring and cyclostationary detectors, SentinelSpread implements three countermeasures:
1. **Frequency-Hopping Spread Spectrum (FHSS):**
   Chips are pseudo-randomly hopped across 8 sub-band frequencies every 32 chips based on an HKDF session key.
   - *Result:* Disperses carrier harmonic energy across multiple bins. **Squaring detection drops from $100\%$ down to $4\%$ at $-12\text{ dB}$ SNR!**
2. **Hamming(7,4) FEC + Block Interleaving:**
   Encodes 4 data bits into 7 code bits with parity check matrix $H$. Corrects single-bit errors per block and disperses burst errors, protecting the crypto bundle near threshold.
3. **Adaptive Transmit Power Policy (`power.py`):**
   Continuously monitors receiver channel state information (CSI) and backs off transmitter power to the minimum margin needed for recovery, preventing the signal from ever entering the interceptor's high-SNR detection regime.

---

## 5. The Web Application & 20-Tool Workbench Architecture

### 5.1 Full-Stack Design (FastAPI + Three.js)
The web application is located in `stego_crypto_api/` and `stego_crypto_frontend/`:
- **Backend:** FastAPI running asynchronous REST endpoints for cryptography, steganography, digital watermarking, and GNU Radio SDR control.
- **Frontend:** Vanilla ES6 modules with **Three.js** rendering an interactive 3D satellite deep-space relay, integrated with a comprehensive 20-tool interactive workbench.
- **Stateless Architecture:** All payloads, images, and audio clips are processed in memory and never stored on disk, ensuring operational security.

---

### 5.2 Password-Protected LSB Image Steganography (Engineered Feature)

In standard image steganography, any party who discovers that data is hidden in LSBs can read the plaintext. SentinelSpread incorporates an advanced **Password-Protected LSB Steganography Engine**:

```
Transmitter Embedding:
[ Secret Message ] + [ Password ]
        |
        v
[ PBKDF2 Key Derivation ] (100,000 rounds SHA-256 + 16B Salt) ---> 256-bit Key
        |
        v
[ AES-256-GCM Encryption ] (12B Nonce + 128-bit Auth Tag)
        |
        v
[ Encrypted Packet: Salt + Nonce + Ciphertext + Tag ]
        |
        v
[ Prepend Magic 'IMGSTE' + 4B Length Indicator ]
        |
        v
[ 1-Bit LSB Replacement across RGBA Channels ] ---> Stego PNG Image
```

#### Verification & Security Guarantees:
- **Correct Password:** PBKDF2 derives the identical 256-bit AES key; AES-GCM verifies the 128-bit authentication tag and extracts the exact message.
- **Wrong Password:** AES-GCM authentication fails immediately with an `InvalidTag` exception, triggering an HTTP 400 alert: *"Incorrect password! Decryption failed."*
- **No Password Entered:** The system detects magic marker `IMGSTE` and rejects extraction: *"This stego image is password-protected. Please enter the password."*
- **Visual Imperceptibility:** Modifying only the least significant bit of color channels results in Peak Signal-to-Noise Ratio (PSNR) $> 50\text{ dB}$ and Mean Squared Error (MSE) $< 0.5$, rendering the modification invisible to the human eye.

---

### 5.3 Audio Steganography & DCT Watermarking
- **Audio Steganography (`audio_stego_engine.py`):** Embeds AES-128-CBC encrypted envelopes into 16-bit PCM WAV audio sample LSBs. Includes real-time waveform visualization, delta mapping, and audio PSNR metrics.
- **Invisible Frequency-Domain Watermarking (`watermark_engine.py`):** Computes $8 \times 8$ Discrete Cosine Transform (DCT) blocks across the image luminance (Y) channel. Embeds ownership watermark bits into mid-frequency DCT coefficients, providing robustness against image compression and cropping.

---

### 5.4 Educational RSA & Primality Engine
- **Textbook BigInt RSA (`rsa_educational.py`):** Visualizes the full mathematical mechanics of RSA without padding for pedagogical clarity: prime generation $p, q$, modulus $n = p \cdot q$, Euler's totient $\phi(n) = (p-1)(q-1)$, public exponent $e$, and private exponent $d \equiv e^{-1} \pmod{\phi(n)}$.
- **Miller-Rabin Primality Tester:** Demonstrates probabilistic primality testing with arbitrary witness rounds, including deterministic detection of Carmichael numbers (e.g., $561$).

---

## 6. Codebase Directory & File-by-File Guide

| Directory / File | Stage / Role | Technical Description |
|---|---|---|
| `run.sh` | Execution | Master shell automation script for starting web app, running tests, and executing demos. |
| `app.py` | Web Entrypoint | Top-level ASGI entrypoint mounting `stego_crypto_api` and `stego_crypto_frontend`. |
| `cli.py` | CLI Interface | Command-line interface for running stage tests, simulations, and benchmarks. |
| `config.yaml` | System Config | Central parameter store (frequencies, sample rates, filter rolloff, spreading factors). |
| `sentinelspread/crypto/encryptor.py` | Stage 1 | AES-256-GCM authenticated payload encryptor & `CryptoBundle` serializer. |
| `sentinelspread/crypto/decryptor.py` | Stage 1 | Session key unwrap & AES-GCM authenticated decryptor. |
| `sentinelspread/crypto/key_mgmt.py` | Stage 1 | RSA-2048 keypair generation, PEM serialization/deserialization. |
| `sentinelspread/input/header.py` | Stage 1 | Protocol binary magic header encoder and validator. |
| `sentinelspread/input/input_handler.py` | Stage 1 | Text string/file and audio PCM WAV ingestion handler. |
| `sentinelspread/input/stego.py` | Stage 1 | Image LSB steganography and visual watermarking. |
| `sentinelspread/modem/mapper.py` | Stage 2 | BPSK and Gray-coded QPSK constellation mappers. |
| `sentinelspread/modem/rrc.py` | Stage 2 | Root-Raised Cosine pulse shaping & matched filtering. |
| `sentinelspread/modem/sync.py` | Stage 2 | Mueller & Müller symbol timing sync and Costas loop carrier recovery. |
| `sentinelspread/channel/awgn.py` | Stage 2 | Additive White Gaussian Noise channel with carrier offset simulation. |
| `sentinelspread/dsss/pn_gen.py` | Stage 3 | LFSR generator for $m$-sequences, Gold codes, and Barker codes. |
| `sentinelspread/dsss/spreader.py` | Stage 3 | Multiplies symbols by PN chips and attaches burst preamble. |
| `sentinelspread/dsss/correlator.py` | Stage 3 | Despreads chip stream using local PN replica with sliding correlation. |
| `sentinelspread/gnuradio/runner.py` | Stage 4 | GNU Radio flowgraph execution wrapper (simulated & ADALM-Pluto hardware). |
| `sentinelspread/detector/statistical.py` | Stage 5 | Energy, Spectral Flatness, Kurtosis, Squaring, and Autocorrelation detectors. |
| `sentinelspread/detector/ml.py` | Stage 5 | Random Forest machine learning covert signal classifier. |
| `sentinelspread/harden/fhss.py` | Stage 5 | Frequency-Hopping Spread Spectrum countermeasure generator. |
| `sentinelspread/harden/fec.py` | Stage 5 | Hamming(7,4) forward error correction with block interleaving. |
| `sentinelspread/harden/power.py` | Stage 5 | Adaptive transmit power control policy. |
| `stego_crypto_api/stego_engine.py` | Web Suite | Password-authenticated LSB image steganography engine. |
| `stego_crypto_api/audio_stego_engine.py` | Web Suite | Audio WAV PCM16 LSB steganography engine. |
| `stego_crypto_api/watermark_engine.py` | Web Suite | Visible and DCT-domain invisible digital watermarking engine. |
| `stego_crypto_frontend/` | Web UI | Three.js 3D satellite visualization and 20-tool workbench. |

---

## 7. Step-by-Step Message Trace (From Text to Air to Text)

To explain the complete journey of a message to the review panel:

1. **User Input:** Plaintext string `"Meet at the north gate, 21:40."` (30 bytes).
2. **Binary Header Attachment:** Input handler adds 16-byte header (`SSPD` magic, type `0x01`, length `30`). Total = 46 bytes.
3. **AES-256-GCM Encryption:** An ephemeral 256-bit AES key and 12-byte nonce encrypt the 46 bytes, generating 46 bytes of ciphertext and a 16-byte authentication tag.
4. **RSA-2048-OAEP Key Wrapping:** The 32-byte AES key is encrypted with Bob's 2048-bit RSA public key, producing a 256-byte wrapped key.
5. **CryptoBundle Assembly:** Binary pack creates a 336-byte bundle:
   `[256B wrapped key | 12B nonce | 16B tag | 46B ciphertext | lengths]`.
6. **Bit Conversion & BPSK Mapping:** 336 bytes = 2,688 bits. Mapped to symbols $s_k \in \{-1.0, +1.0\}$.
7. **DSSS Spreading (SF=16):** Each symbol is multiplied by 16 chips from an $m$-sequence PN generator, producing $2,688 \times 16 = 43,008$ chips.
8. **Preamble Attachment:** A 255-chip synchronization Barker/M-preamble is prepended.
9. **Pulse Shaping:** Upsampled to 4 samples/chip and passed through the TX RRC filter ($\alpha=0.35$), generating 173,052 complex samples.
10. **Channel Degradation:** Transmitted through an AWGN channel with $-8.0\text{ dB}$ SNR and $+0.0005$ carrier offset. The signal is buried under static.
11. **Preamble Correlation & Coarse Acquisition:** Receiver slides local preamble copy across raw samples, detecting the cross-correlation spike and locking frame timing.
12. **Despreading:** Correlates with the synchronized local PN sequence, collapsing wideband noise and concentrating signal energy by $+12.04\text{ dB}$.
13. **Costas Loop Tracking:** Tracks carrier phase error on the despread symbols and resolves any $180^\circ$ phase ambiguity.
14. **Demapping:** Decides bits based on symbol sign ($\text{sign} > 0 \to 1$, $< 0 \to 0$).
15. **Crypto Unwrapping:** RSA private key decrypts the 256-bit AES key.
16. **AEAD Verification:** AES-GCM computes the authentication tag over the ciphertext. If matched, it decrypts the 46 bytes.
17. **Header Strip & Delivery:** Verifies `SSPD` header and returns: `"Meet at the north gate, 21:40."` with **0 bit errors**.

---

## 8. Comprehensive Viva & Review Defense Q&A

### Q1: Why is DSSS preferred over simple cryptography?
> *"Cryptography protects content confidentiality, but leaves communication presence completely visible. In high-threat environments, RF interceptors can detect transmissions, analyze traffic patterns, and locate the transmitter. DSSS achieves Low Probability of Intercept (LPI) and Low Probability of Detection (LPD) by spreading energy below the channel noise floor."*

### Q2: What is Processing Gain and how is it derived?
> *"Processing gain is the ratio of spread bandwidth to data bandwidth: $G_p = 10 \log_{10}(SF)$. Because the receiver multiplies the incoming signal by a synchronized replica of the deterministic PN code, the signal energy coherently integrates, while uncorrelated noise power is divided by $SF$. For $SF=128$, $G_p = 21.07\text{ dB}$."*

### Q3: Why did the classic receiver fail below $+4\text{ dB}$ while your despread-first receiver works at $-15\text{ dB}$?
> *"In a classic receiver, symbol timing recovery (Mueller & Müller) and carrier tracking (Costas loop) operate on raw chips before despreading. At negative SNR, noise drowns the chips, causing synchronizers to slip and lose lock. Our despread-first receiver correlates the burst preamble and applies despreading FIRST. This injects the full $+12$ to $+21\text{ dB}$ processing gain advantage before carrier tracking, allowing the Costas loop to operate on clean, despread symbols."*

### Q4: Why is AES-256-GCM used instead of AES-CBC?
> *"AES-GCM is an Authenticated Encryption with Associated Data (AEAD) cipher. It produces a 128-bit authentication tag. In noisy covert channels or adversarial jamming environments, bit corruption must be caught immediately. GCM guarantees that even a single flipped bit causes immediate authentication rejection, preventing corrupted or malicious payload delivery."*

### Q5: What is the 'SNR Wall' in energy detection?
> *"In theoretical radiometry, arbitrarily weak signals can be detected with infinite integration time. In reality, receiver noise temperature and gain drift by $\pm 0.5\text{ dB}$. When the covert signal power is smaller than this uncertainty window, the radiometer cannot mathematically distinguish between a weak transmission and a slightly warm noise floor."*

### Q6: How does Frequency Hopping (FHSS) defeat the Carrier-Squaring detector?
> *"Squaring a BPSK signal cancels the $\pm 1$ phase modulation, producing an unmodulated carrier tone at $2f_c$. By pseudo-randomly hopping across 8 sub-bands every 32 chips, the carrier tone's energy is dispersed across multiple frequency bins, reducing squaring detection rates from $100\%$ down to $4\%$."*

### Q7: How does your new Password-Protected Image Steganography work?
> *"We integrated PBKDF2-HMAC-SHA256 key derivation (100,000 iterations) with AES-256-GCM encryption. When a password is provided, a random 16-byte salt and 12-byte nonce encrypt the payload before LSB embedding. Only an extractor who supplies the exact password can decrypt the payload; wrong or missing passwords fail immediately with an authentication error."*
