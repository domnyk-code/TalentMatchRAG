# GraphRAG vs Naive RAG Comparison Results

## Summary
- **GraphRAG Wins**: 21
- **Naive RAG Wins**: 4
- **Ties**: 17
- **GraphRAG Win Rate**: 50.0%

- **GraphRAG Avg Quality**: 0.13
- **Naive RAG Avg Quality**: 0.05

## Performance by Category

### Counting
- GraphRAG: 0/6 (0.0%)

### Filtering
- GraphRAG: 4/6 (66.7%)

### Aggregation
- GraphRAG: 2/6 (33.3%)

### Sorting
- GraphRAG: 3/6 (50.0%)

### Multi_Hop_Reasoning
- GraphRAG: 4/6 (66.7%)

### Temporal_Reasoning
- GraphRAG: 3/6 (50.0%)

### Complex_Combinations
- GraphRAG: 5/6 (83.3%)

## Detailed Results

| # | Question | Category | GraphRAG Answer | Naive RAG Answer | Ground Truth | Winner |
|---|----------|----------|-----------------|------------------|--------------|--------|
| 1 | How many people have Python programming skills? | counting | There are 10 people in the dat... | Based on the provided CV conte... | 20 | Tie |
| 2 | How many people have worked at Google? | counting | There are 0 people in the data... | Based on the provided context,... | Zero | Tie |
| 3 | What is the total number of people with AWS certif... | counting | There are 6 people in the data... | Based on the provided context,... | 16 | Tie |
| 4 | How many people have Master's degrees? | counting | There are 0 people in the data... | Based on the provided context,... | One | Tie |
| 5 | How many people are located in New Katie? | counting | There is 1 person in the datab... | Based on the context provided:... | One | Tie |
| 6 | How many people have both Docker and Kubernetes sk... | counting | There are 7 people in the data... | Based on the provided context,... | 25 | Tie |
| 7 | List all people who have both React and Node.js sk... | filtering | The people who have both React... | Based on the provided context,... | Shannon White, Antonio Kelly, ... | GraphRAG |
| 8 | Find all developers with more than 5 years of Pyth... | filtering | I’m unable to determine that f... | Based on the context provided,... | Shannon White, Belinda Campbel... | Tie |
| 9 | Show me people who have AWS certifications and wor... | filtering | There are 4 people who have AW... | Based on the provided context,... | Antonio Kelly, Joanne Murphy, ... | GraphRAG |
| 10 | Find all people who studied Computer Science and h... | filtering | There are 10 people who studie... | Based on the provided context,... | Shannon White, Antonio Kelly, ... | GraphRAG |
| 11 | List people who worked at both startups and large ... | filtering | I can’t determine that from th... | Based on the provided context,... | Shannon White, Susan Lee, John... | Tie |
| 12 | Find all senior developers with leadership experie... | filtering | There are 5 people who are sen... | Based on the provided context,... | Shannon White, Antonio Kelly, ... | GraphRAG |
| 13 | What is the average years of experience across all... | aggregation | The average years of experienc... | Based on the provided context,... | 9.07 | GraphRAG |
| 14 | What is the most common programming language skill... | aggregation | I can’t retrieve that exact re... | Based on the provided context,... | Java (Advanced/Expert level ap... | Tie |
| 15 | What is the average number of skills per person? | aggregation | There are 30 people with at le... | Based solely on the provided C... | 14.3 | Naive RAG |
| 16 | Which city has the most candidates? | aggregation | There is a ten-way tie — the f... | Based on the provided context,... | Port Paula | Tie |
| 17 | What percentage of people have cloud certification... | aggregation | 20 out of 31 people have cloud... | Based on the provided context,... | 73% | GraphRAG |
| 18 | What is the most frequently mentioned company? | aggregation | The most frequently mentioned ... | Based on the provided context,... | Blue Harbor | Tie |
| 19 | Who are the top 3 most experienced developers? | sorting | The top 3 most experienced dev... | Based on the provided context,... | William Beck, Blake Kane, Mark... | Tie |
| 20 | List the 5 people with the most programming langua... | sorting | Top 5 people with the most pro... | Based solely on the provided c... | Jonathan Watson, Lindsey Norri... | GraphRAG |
| 21 | Rank all candidates by their number of certificati... | sorting | There are 31 people considered... | Based only on the provided con... | Mark Burns, Casey Hebert, Will... | GraphRAG |
| 22 | Who has the most diverse skill set? | sorting | Becky Watson has the most dive... | Based on the context provided,... | Lindsey Norris | Tie |
| 23 | List people in order of their career progression | sorting | Do you mean “career progressio... | Based only on the visible cont... | Casey Hebert, William Beck, Jo... | Tie |
| 24 | Which candidates have the most company experience? | sorting | Top company experience: 4 comp... | Based on the provided CV conte... | William Beck, Blake Kane | GraphRAG |
| 25 | Find all pairs of people who attended the same uni... | multi_hop_reasoning | I couldn't find any pairs — th... | Based on the provided context,... | Shannon White, Janet Malone â€... | Naive RAG |
| 26 | Which people have worked at the same companies? | multi_hop_reasoning | There are 10 unordered pairs o... | Based on the provided context,... | Shannon White, Antonio Kelly, ... | GraphRAG |
| 27 | Find developers who have complementary skills for ... | multi_hop_reasoning | Here are candidates identified... | Based on the provided context ... | Shannon White, Richard Savage,... | GraphRAG |
| 28 | Identify people who could mentor others based on s... | multi_hop_reasoning | I identified people who could ... | Based on the provided context,... | Shannon White, Antonio Kelly, ... | GraphRAG |
| 29 | Find all connections between people through shared... | multi_hop_reasoning | There are 10 connections (unor... | Based on the provided CV conte... | Shannon White, Antonio Kelly, ... | GraphRAG |
| 30 | Which people have similar career paths? | multi_hop_reasoning | Do you mean “similar career pa... | Based on the provided CV conte... | Shannon White, Antonio Kelly, ... | Tie |
| 31 | Who graduated most recently? | temporal_reasoning | The most recent graduate in th... | Based on the provided context,... | Allison Petty | Tie |
| 32 | Find people who started their careers in the same ... | temporal_reasoning | Here are people who share the ... | Based on the provided CV conte... | Shannon White, Susan Lee, Jane... | GraphRAG |
| 33 | Which certifications were obtained in the last 5 y... | temporal_reasoning | Certifications earned in the l... | Based on the provided context,... | Google Cloud Professional â€” ... | Naive RAG |
| 34 | Who has the longest tenure at a single company? | temporal_reasoning | The longest single-company ten... | Based on the provided context,... | William Beck | Tie |
| 35 | Find people who changed careers after 2020 | temporal_reasoning | I looked for WORKED_AT or HOLD... | Based on the provided context,... | Janet Malone, DVM, William Bec... | GraphRAG |
| 36 | Which candidates have the most recent work experie... | temporal_reasoning | Top candidates by most recent ... | Based on the provided context ... | Shannon White, Antonio Kelly, ... | GraphRAG |
| 37 | Find Python developers with AWS certifications who... | complex_combinations | People who match all three cri... | Based ONLY on the provided con... | Mary Ellis, Daniel Barron, Mar... | GraphRAG |
| 38 | List all senior developers with both frontend and ... | complex_combinations | There are 10 senior developers... | Based on the provided context,... | Shannon White, Richard Savage,... | GraphRAG |
| 39 | Find people with machine learning skills who worke... | complex_combinations | There are 10 people who have M... | Based on the provided CV conte... | Shannon White, Susan Lee, Jane... | GraphRAG |
| 40 | Identify candidates with both technical skills and... | complex_combinations | People who have both technical... | Based on the provided context ... | Shannon White, Susan Lee, Jane... | GraphRAG |
| 41 | Find full-stack developers with startup experience... | complex_combinations | There are 0 people in the data... | Based on the provided context,... | None | Naive RAG |
| 42 | List all candidates suitable for a DevOps role bas... | complex_combinations | There are 10 candidates identi... | Based on the provided context,... | Kimberly Young, Blake Kane, Li... | GraphRAG |