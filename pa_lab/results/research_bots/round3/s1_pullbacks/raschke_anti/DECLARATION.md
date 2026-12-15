# Idea 15: Raschke "Anti" - stochastic hook in the direction of the trend (declared 2026-12-15, before any data)

Source: scout_social.md section 2 (Street Smarts / LBR manual: stochastic 7, smoothing 4, %D 10; trend = slope of %D;
%K pulls back against it and hooks back; buy stop above the hook bar; stop below the pullback low; quick 2-4 bar
trade). Shared rules: ../COMMON_DECLARATION.md (all apply).

Why it might work: a short counter-move inside a still-rising slow momentum line is a pause, not a reversal; the
stop entry demands that price resumes before buying.

## Rule (long; short mirror)
- raw%K = 100 x (close - lowest low 7) / (highest high 7 - lowest low 7); %K = SMA4(raw%K); %D = SMA10(%K).
- Signal (hook) bar i: %D[i] > %D[i-1] (rising); %K[i-1] < %K[i-2] (K was pulling back); %K[i] > %K[i-1] (hook up).
- Vague part A: off = any such hook; on = the pullback must have reached the %D line (%K[i-1] <= %D[i-1]).
- Entry: buy stop 1 tick above high[i], live for the next 1 bar only, cancelled if price trades below low[i] first.
- Time stop N = 4 bars (Raschke's 2-4 bar trade). Versions: 17,280.
