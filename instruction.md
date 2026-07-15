Parse the Apache-style access log at `/app/access.log` and write a summary to
`/app/report.json`.

The file must be a JSON object that includes at least these fields:

- `total_requests` (integer): number of non-empty lines in the log (one request
  per line).
- `unique_clients` (integer): number of distinct client IP addresses. The
  client IP is the first whitespace-separated field on each line.
- `requests_per_client` (object): map of each client IP to how many requests
  came from that IP.
- `requests_per_path` (object): map of each request path to how many times it
  was requested. Extract the path from the quoted request string
  (`"METHOD /path HTTP/1.x"`).
- `top_path` (string): the path with the highest request count. If there is a
  tie, use the path that appears first when paths are ordered by descending
  count (same as `Counter.most_common`).

Do not write any other output path for grading; only `/app/report.json` is
checked.
