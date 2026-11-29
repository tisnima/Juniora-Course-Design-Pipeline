# Evidence behind the playbook

Read on 2026-11-29 from Metabase (database 8, ClickHouse; add `FINAL` to tables).
Re-run a card for one course with `run_saved_question` and a course filter.

## Dashboard 155: Course Engagement & Churn, root causes (last 6 months)
Churn = no progress for 30+ days. About 133k mid-course churns.

| card | what it shows | key numbers used |
|---|---|---|
| 2915 | headline | 43.5% of churn at a section start; 0.25% inside text |
| 2914 | quit rate by step type | classic lesson page 10.6%; video in section 3.9%; problem 4.8%; micro text 0.25-2% |
| 2925 | section length vs quitting | start-of-section loss 3.3% (1-3 steps), 1.5% (4-6), 0.5% (7-10); in-section ~1.7% flat |
| 2927 | quit by position | main courses lose 48% by 10% of the course; starters 22% |
| 2916 | gate outcome | wrong-then-right < 0.1% churn; never right: 78% blocked (CC), 49% (MCQ) |
| 2918 | first-try band vs blocked | 10-20% → 26% blocked; 30-40% → 12%; > 40% → 1-2% |
| 2919 | what churned learners did at a gate/problem | MCQ: 11.6k left without answering vs 3.4k wrong; 44% of problem quitters had only wrong answers |
| 2917 | top blocker questions | completion `6ddbieiv` 68% never right; ~46% of completion learners never typed an accepted answer |
| 2920 | top churn points | interactive «چاپلوس ۱» 713/713; AI for Oceans at section start 6.4% (18.6% in the starter); ai-1 video at section start 24.5%; «سرفصل‌ها» 46%, «هدف کلی» 22% |
| 2921 | course funnel | per-course start → finish |
| 2922 | course length vs completion | starters 19-40 steps 42-66%; code-up-starter 64 steps 38%; mains > 150 steps mostly < 25% |
| 2924 | days studied vs completion | main 1 day 1.9%, 2 days 13%, 4-7 days 43%; starter 1 day 48%, 2 days 78% |
| 2923 | comeback after N idle days | main: 41% after 1 day, 20% after 7 |
| 2926 | study-day distribution | ~60% study only one day |
| 2929, 2930 | content quality | problem attempts: ai-1 5.8, block-up-1 9.2, web-2 15.4 |
| 2931 | content quality (heavy) | timed out; not used |

## Dashboard 161: 1st Course Stats (level 1 of 8 tracks; 19-56 active learners each)

| card | what it shows | key numbers used |
|---|---|---|
| 2978 | completion by track | بلوک‌آپ 5%, کدآپ 14%, کدپلاس 14%, وب‌آپ 33%, طراحی محصول 35%, کدبات 46%, هک 48%, سواد مالی 50% |
| 3015 | stall point per course | block-up «کارگاه نقاشی» 67%; web final project 20%; finance final project 17%; code-up «ایراد حین اجرا» 15.8%; code-plus «چاپ کردن» 30% |
| 3016 | status of non-finishers | |
| 3019 | blocking questions | |
| 2981 | time to complete | |
| 3017 | study days | |
