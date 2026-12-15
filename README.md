# us-closes

板块温度计（brief2.py）用的美股收盘价。GitHub Actions 在美东收盘后（UTC 21:35 起，每小时一次，到 UTC 01:35）
用 yfinance 下载 81 只标的的复权收盘价，写到 `data/closes/YYYY-MM.json`。仓库须为公开，routine 才能从
raw.githubusercontent.com 读取。数据来自 Yahoo Finance，仅供个人研究。
