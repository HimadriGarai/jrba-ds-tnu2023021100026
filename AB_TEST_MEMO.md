# A/B Testing Decision Memo

**To:** Mr. Senthil Kumar  
**Subject:** Evaluation of the New Checkout Experience (A/B Test)

## 1. Question

The purpose of this experiment is to determine whether the new checkout experience (Group B) improves the conversion rate compared with the existing checkout experience (Group A). We also evaluate revenue per user and differences across Android, Desktop and iOS devices.

## 2. Was the test fair and big enough?

The experiment included 24,000 users: 12,018 in Group A and 11,982 in Group B. The Sample Ratio Mismatch (SRM) p-value was 0.8162, which is greater than 0.01. Therefore, there is no evidence that the 50/50 random allocation was broken.

The required sample size was 10,317 users per group to detect a 0.8 percentage-point improvement from a 4% baseline conversion rate, at a 5% significance level and 80% power. Both groups exceeded this requirement. The experiment was therefore sufficiently large for the planned effect.

## 3. Results

| Metric | Group A | Group B |
|---|---:|---:|
| Users | 12,018 | 11,982 |
| Conversion rate | 3.88% | 4.63% |
| Revenue per user | Rs 78.45 | Rs 81.56 |

Group B improved conversion by 0.75 percentage points. The z-score was 2.896 and the two-sided p-value was 0.0038. The 95% confidence interval was +0.24 to +1.27 percentage points, indicating a statistically significant conversion improvement.

Revenue per user was Rs 3.11 higher in Group B, but the Welch test p-value was 0.5886. This is not statistically significant, so we cannot conclude that the new checkout increases revenue per user.

Although Group B converted more users, the average spending per buyer was slightly lower. This may have offset some of the benefit from the higher conversion rate. The revenue-per-user difference is not statistically significant, so we cannot confirm an improvement in overall revenue.

## 4. Segments

| Device | Conversion A | Conversion B | Difference | Bonferroni p-value |
|---|---:|---:|---:|---:|
| Android | 3.43% | 4.70% | +1.26 points | 0.0003 |
| Desktop | 4.46% | 5.29% | +0.83 points | 0.4029 |
| iOS | 4.63% | 3.31% | -1.32 points | 0.1152 |

Android shows a statistically significant improvement after correcting for three segment comparisons. Desktop has no statistically significant result. iOS has a lower observed conversion rate in Group B, but its adjusted p-value is 0.1152, above 0.05. Therefore, the iOS result alone is not strong enough to conclude that the new checkout harms iOS users.

## 5. Recommendation

I recommend a cautious, monitored rollout of the new checkout rather than an immediate assumption that it improves every business outcome. The overall conversion improvement is statistically significant, and the Android result is particularly encouraging. However, the revenue result is inconclusive, and the iOS signal deserves further investigation.

Before a full rollout, I recommend monitoring conversion rate, revenue per user, average order value and checkout abandonment separately for Android, Desktop and iOS. We should conduct a follow-up experiment with a predefined sample size and duration to confirm the results, especially for iOS users.

## 6. Limits

The experiment shows statistical evidence of higher conversion, but statistical significance does not automatically mean higher profit. Revenue per user has not shown a statistically significant improvement. Segment comparisons also involve multiple testing, which is why the Bonferroni correction is important.

The team should avoid peeking: checking p-values every day and stopping as soon as one falls below 0.05 increases the chance of a false-positive result. The test should use a planned sample size and stopping date, with results evaluated at the end. Other factors, such as customer behaviour over time and device-specific experience, may also need further investigation.