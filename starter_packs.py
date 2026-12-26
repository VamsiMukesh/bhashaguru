STARTER_PACKS = {
    "Python Decorators & Closures": {
        "category": "Python & Dev",
        "level": "Intermediate",
        "read_time": "4 min",
        "summary": "How functions remember outer scope, wrap extra logic cleanly with @syntax, and power logging, auth, and caching.",
        "cheat_lines": [
            "Closures capture outer-scope variables inside a returned inner function.",
            "Decorators wrap a function without rewriting its core logic.",
            "Use functools.wraps(fn) so metadata like __name__ and docstrings survive.",
        ],
        "notes": (
            "CORE CONCEPTS:\n"
            "In Python, functions are first-class objects: you can pass them as arguments, return them from other functions, and assign them to variables. "
            "A closure is an inner function that remembers variables from its enclosing lexical scope even after the outer function has finished executing.\n\n"
            "HOW DECORATORS WORK:\n"
            "A decorator is a callable that accepts a function, wraps extra logic before and/or after calling it inside a wrapper(*args, **kwargs) function, and returns the wrapper. "
            "Writing @timer above def fetch_data() is syntactic sugar for fetch_data = timer(fetch_data). "
            "Always forward *args and **kwargs and return the wrapped function's result, otherwise return values silently become None.\n\n"
            "REAL-WORLD USES:\n"
            "Logging call parameters, measuring execution latency, checking login/role permissions, retrying flaky network calls, rate limiting, and memoization (@functools.lru_cache). "
            "Decorators can also accept parameters themselves using a three-layer structure: decorator_factory(arg) -> decorator(fn) -> wrapper(*args, **kwargs).\n\n"
            "COMMON TRAPS:\n"
            "1) Forgetting 'return result' inside wrapper() loses the original function's output. "
            "2) Forgetting @functools.wraps(fn) overwrites __name__ and docstrings with 'wrapper'. "
            "3) Stacking order matters: the decorator closest to def executes first when wrapping, and the outermost runs first at call time. "
            "4) Late-binding closures inside loops capture the final loop variable value unless bound via default argument (lambda x=i: x)."
        ),
        "keyterms": "decorator, closure, wrapper, @syntax, functools.wraps, args, kwargs, lru_cache, scope",
        "sample_doubts": [
            "Why do we need closures before understanding decorators?",
            "What breaks if I forget 'return func(*args, **kwargs)' in a wrapper?",
            "Explain stacking order when two decorators sit on one function.",
        ],
        "flashcards": [
            {"q": "What makes a function a closure?", "a": "It is defined inside another function and retains access to variables from the enclosing scope even after the outer function returns."},
            {"q": "What does @my_dec above def f() actually do?", "a": "It runs f = my_dec(f) at definition time, replacing f with the returned wrapper callable."},
            {"q": "Why use @functools.wraps(func)?", "a": "It copies the original function's __name__, __doc__, and metadata onto the wrapper so debugging and docs stay accurate."},
        ],
    },
    "Python Asyncio & Concurrency": {
        "category": "Python & Dev",
        "level": "Intermediate",
        "read_time": "5 min",
        "summary": "Event loops, async/await coroutines, gathering concurrent I/O calls, and when to pick threads or processes over asyncio.",
        "cheat_lines": [
            "asyncio shines on I/O-bound waiting (APIs, DBs), not heavy CPU math.",
            "Calling an async def returns a coroutine object—it only runs when awaited.",
            "Blocking calls like time.sleep() freeze the entire single-threaded event loop.",
        ],
        "notes": (
            "CONCURRENCY VS PARALLELISM:\n"
            "Concurrency is managing many tasks by switching between them while they wait (like one chef juggling boiling pots). "
            "Parallelism is executing tasks simultaneously on multiple CPU cores (like multiple chefs chopping together).\n\n"
            "HOW ASYNCIO WORKS:\n"
            "asyncio runs a cooperative single-threaded event loop. An async def function defines a coroutine; calling it does not run the body until scheduled with await, asyncio.create_task(), or asyncio.gather(). "
            "When a coroutine hits an await on non-blocking I/O (HTTP call, DB query, asyncio.sleep), it yields control back to the loop so other tasks make progress.\n\n"
            "CHOOSING THE RIGHT TOOL (AND THE GIL):\n"
            "Because standard CPython threads contend on the Global Interpreter Lock (GIL) for Python bytecode, use:\n"
            "- asyncio for thousands of high-latency I/O connections (web scrapers, API gateways, chat servers).\n"
            "- threading (ThreadPoolExecutor) for blocking third-party I/O libraries that lack async support.\n"
            "- multiprocessing for CPU-bound work like image processing, encryption, or heavy number crunching.\n\n"
            "COMMON TRAPS:\n"
            "1) Running time.sleep(5) or requests.get() inside async def blocks every other task on the loop. "
            "2) Writing 'await task1(); await task2()' sequentially instead of asyncio.gather(task1(), task2()). "
            "3) Forgetting to keep a reference to background tasks created via create_task(), risking garbage collection mid-run."
        ),
        "keyterms": "asyncio, event loop, coroutine, async, await, gather, GIL, I/O-bound, CPU-bound, multiprocessing",
        "sample_doubts": [
            "Why doesn't asyncio speed up heavy matrix multiplication?",
            "What is the difference between awaiting sequentially vs asyncio.gather?",
            "How does time.sleep() break an async web server?",
        ],
        "flashcards": [
            {"q": "What happens if you call my_async_fn() without await?", "a": "The body does not execute—Python just returns an unscheduled coroutine object (and warns if discarded)."},
            {"q": "When should you pick multiprocessing over asyncio?", "a": "For CPU-bound tasks (video encoding, ML loops, heavy parsing) that need multiple CPU cores in parallel."},
            {"q": "What does await actually tell the event loop?", "a": "Pause this coroutine here until the awaited operation completes, and run other ready tasks meanwhile."},
        ],
    },
    "Git Internals & Branching": {
        "category": "Python & Dev",
        "level": "Beginner",
        "read_time": "4 min",
        "summary": "Snapshots over diffs, HEAD, merge vs rebase, stashing, recovering lost commits with reflog, and safe undo habits.",
        "cheat_lines": [
            "Branches are just lightweight 41-byte pointers to commit hashes.",
            "Rebase rewrites history—never rebase commits already shared on main.",
            "git reflog tracks local HEAD moves so deleted commits are usually recoverable.",
        ],
        "notes": (
            "CORE MENTAL MODEL:\n"
            "Git stores snapshots (commits pointing to tree and blob objects), not simple file diffs. "
            "A commit contains a snapshot hash, parent commit hash(es), author, timestamp, and message. "
            "A branch is just a movable pointer to a commit; HEAD points to the current branch (or directly to a commit in detached HEAD state).\n\n"
            "THREE AREAS:\n"
            "Working Directory (edited files) -> Staging Area / Index (git add) -> Local Repository (git commit) -> Remote (git push).\n\n"
            "MERGE VS REBASE:\n"
            "git merge preserves exact chronological branching with a merge commit—safe on shared branches. "
            "git rebase replays your feature commits onto a new base commit, producing a clean linear history—great on local feature branches, dangerous on shared branches because commit hashes change.\n\n"
            "UNDOING SAFELY:\n"
            "- git revert <hash>: creates a NEW inverse commit (safe for pushed history).\n"
            "- git reset --soft HEAD~1: undoes the commit while keeping changes staged.\n"
            "- git reset --hard: discards working changes—use cautiously.\n"
            "- git reflog: safety net recording where HEAD pointed recently so accidental resets or deleted branches can be restored."
        ),
        "keyterms": "commit, HEAD, staging, merge, rebase, revert, reset, reflog, cherry-pick, detached HEAD",
        "sample_doubts": [
            "What is the safest way to undo a commit I already pushed to main?",
            "Why do teams say 'never rebase a shared branch'?",
            "Explain the difference between git reset --soft and --hard.",
        ],
        "flashcards": [
            {"q": "What is a Git branch internally?", "a": "A lightweight movable pointer (a text file holding a commit SHA-1 hash) rather than a full copy of project files."},
            {"q": "Merge vs Rebase in one line?", "a": "Merge keeps original history by adding a merge commit; rebase replays your commits on top of another base for a linear history."},
            {"q": "Which command rescues commits lost after a bad hard reset?", "a": "git reflog, which shows recent local HEAD positions so you can check out or reset back to them."},
        ],
    },
    "Data Structures & Big-O": {
        "category": "Python & Dev",
        "level": "Beginner",
        "read_time": "5 min",
        "summary": "Pick the right structure fast—arrays, hash maps, stacks, queues, trees, heaps—with practical time complexity trade-offs.",
        "cheat_lines": [
            "Hash maps trade extra memory for O(1) average key lookups.",
            "Sorted arrays unlock O(log n) binary search, not O(n) scans.",
            "Big-O describes how runtime grows as input size n scales—not clock milliseconds.",
        ],
        "notes": (
            "COMPLEXITY BASICS:\n"
            "Big-O measures worst-case growth rate as n grows: O(1) constant, O(log n) halving, O(n) linear pass, O(n log n) efficient sort (Timsort/Mergesort), O(n^2) nested loops.\n\n"
            "CORE STRUCTURES & WHEN TO PICK THEM:\n"
            "- Dynamic Array / Python list: O(1) index access and amortized append, O(n) insert/delete at index 0.\n"
            "- Hash Map / dict & set: O(1) average lookup/insert via hashing; watch hash collisions and unordered assumptions.\n"
            "- Stack (LIFO): undo history, call stack, balanced parentheses, DFS.\n"
            "- Queue / deque (FIFO): task scheduling, rate limiters, BFS shortest path in unweighted graphs.\n"
            "- Binary Heap / Priority Queue (heapq): O(log n) push/pop for min/max, great for Top-K problems and Dijkstra.\n"
            "- Tree / Trie: hierarchical data (file systems, DOM) and O(L) prefix autocomplete.\n\n"
            "COMMON INTERVIEW TRAP:\n"
            "Using 'x in my_list' inside a loop silently turns O(n) logic into O(n^2); converting my_list to a set drops membership checks to O(1) average."
        ),
        "keyterms": "Big-O, hash map, array, stack, queue, deque, heap, BFS, DFS, binary search, trie",
        "sample_doubts": [
            "Why is checking 'in' inside a loop on a list secretly O(n^2)?",
            "When should I use a heap instead of sorting the whole list?",
            "Why does BFS use a queue while DFS uses a stack?",
        ],
        "flashcards": [
            {"q": "Average lookup time for Python list vs set?", "a": "List is O(n) linear scan; set (hash table) is O(1) average lookup."},
            {"q": "Which structure solves 'find the top 10 smallest items out of 1 million' best?", "a": "A size-10 max-heap: O(n log k) time and O(k) memory instead of sorting all n items."},
            {"q": "What is the time complexity of binary search?", "a": "O(log n), provided the input is sorted and supports random index access."},
        ],
    },
    "REST APIs & HTTP Status Codes": {
        "category": "Backend & Cloud",
        "level": "Beginner",
        "read_time": "4 min",
        "summary": "Methods, idempotency, 2xx–5xx status codes, JWT vs sessions, pagination, CORS, and designing clean endpoints.",
        "cheat_lines": [
            "401 means 'Who are you?' (unauthenticated); 403 means 'I know you, no access' (unauthorized).",
            "Idempotent methods (GET, PUT, DELETE) give the same server state if retried.",
            "Always paginate list endpoints and return 429 with Retry-After under rate limits.",
        ],
        "notes": (
            "REST PRINCIPLES & METHODS:\n"
            "REST models resources as nouns (/users/42/orders), not verbs (/getUserOrders). "
            "HTTP verbs express actions: GET (read, safe & idempotent), POST (create, NOT idempotent), PUT (full replace, idempotent), PATCH (partial update), DELETE (remove, idempotent). "
            "Statelessness means every request carries its own authentication and context, letting load balancers route requests to any server instance.\n\n"
            "MUST-KNOW STATUS CODES:\n"
            "200 OK | 201 Created | 204 No Content | 304 Not Modified | 400 Bad Request (malformed input) | 401 Unauthorized (missing/invalid auth) | "
            "403 Forbidden (valid auth, insufficient permission) | 404 Not Found | 409 Conflict (duplicate email) | 422 Unprocessable Entity (validation failed) | "
            "429 Too Many Requests (rate limit) | 500 Internal Server Error | 502 Bad Gateway | 503 Service Unavailable.\n\n"
            "AUTH, CORS & SCALING:\n"
            "Sessions store state on server/Redis via opaque cookie ID; JWTs encode signed claims statelessly (harder to revoke before expiry—use short TTL + refresh tokens). "
            "CORS is a browser security policy requiring server headers (Access-Control-Allow-Origin), not a Postman/curl check. "
            "Use cursor-based pagination over OFFSET/LIMIT for large live tables."
        ),
        "keyterms": "REST, HTTP, idempotent, GET, POST, PUT, PATCH, 401, 403, 429, JWT, CORS, stateless",
        "sample_doubts": [
            "Explain 401 vs 403 with a building security-guard analogy.",
            "Why does CORS fail in the browser but succeed in Postman?",
            "When should I choose PUT vs PATCH on an update endpoint?",
        ],
        "flashcards": [
            {"q": "Which HTTP status code means 'logged in, but lacks permission'?", "a": "403 Forbidden (401 means missing or invalid credentials)."},
            {"q": "Why is POST not considered idempotent?", "a": "Retrying the same POST twice can create two duplicate records unless you pass an Idempotency-Key."},
            {"q": "What is the main drawback of long-lived JWTs?", "a": "Because they are stateless, you cannot easily revoke a stolen token early without adding a server-side denylist."},
        ],
    },
    "SQL Joins, Indexing & ACID": {
        "category": "Backend & Cloud",
        "level": "Intermediate",
        "read_time": "5 min",
        "summary": "JOIN behaviors, WHERE vs HAVING, B-tree indexes, composite column order, ACID guarantees, and fixing N+1 queries.",
        "cheat_lines": [
            "WHERE filters rows before grouping; HAVING filters aggregated groups.",
            "Indexes speed up SELECT reads but slow down INSERT/UPDATE writes and add storage.",
            "Watch the N+1 problem: fetching 100 parents + 100 separate child queries kills latency.",
        ],
        "notes": (
            "SQL JOINS:\n"
            "INNER JOIN returns only matching keys from both tables. LEFT JOIN keeps every left row (NULLs on right if unmatched). "
            "RIGHT JOIN keeps every right row. FULL OUTER JOIN keeps all rows from both. Self-join links a table to itself (e.g., employees -> manager_id).\n\n"
            "QUERY CLAUSES & ORDER:\n"
            "Execution order is FROM/JOIN -> WHERE -> GROUP BY -> HAVING -> SELECT -> ORDER BY -> LIMIT. "
            "That is why column aliases defined in SELECT cannot usually be referenced inside WHERE.\n\n"
            "INDEXING TRADE-OFFS:\n"
            "Most relational DBs default to B-tree indexes for O(log n) range and equality lookups instead of full table scans. "
            "In a composite index (a, b), queries filtering on (a) or (a, b) use it well (leftmost prefix rule), while filtering only on (b) often skips it. "
            "Every extra index slows writes (INSERT/UPDATE/DELETE) and consumes disk/RAM.\n\n"
            "ACID & PERFORMANCE:\n"
            "Atomicity (all or nothing), Consistency (invariants/constraints hold), Isolation (concurrent txns don't corrupt each other), Durability (committed survives crashes). "
            "Use JOIN or batch IN queries to eliminate N+1 loops from ORMs."
        ),
        "keyterms": "INNER JOIN, LEFT JOIN, HAVING, GROUP BY, B-tree, composite index, ACID, N+1, table scan",
        "sample_doubts": [
            "Why does a composite index on (city, age) help 'WHERE city=...' but not 'WHERE age=...'?",
            "Why can't I put COUNT(*) inside a WHERE clause?",
            "What is the N+1 query problem and how do you spot it?",
        ],
        "flashcards": [
            {"q": "What does LEFT JOIN put in right-table columns with no match?", "a": "NULL values, while still preserving every row from the left table."},
            {"q": "What do the four letters of ACID stand for?", "a": "Atomicity, Consistency, Isolation, and Durability."},
            {"q": "Why shouldn't you index every single column in a table?", "a": "Each index adds disk/RAM overhead and forces extra maintenance work on every INSERT, UPDATE, and DELETE."},
        ],
    },
    "System Design Fundamentals": {
        "category": "Backend & Cloud",
        "level": "Intermediate",
        "read_time": "6 min",
        "summary": "Load balancing, caching strategies, CDNs, database replication vs sharding, queues, and the CAP theorem.",
        "cheat_lines": [
            "Cache-aside checks Redis first, falls back to DB on miss, then populates cache.",
            "Replication copies data for read scaling; sharding splits data for write/storage scaling.",
            "Under a network partition (P), distributed systems trade off Consistency (C) vs Availability (A).",
        ],
        "notes": (
            "SCALING HORIZONTALLY:\n"
            "Vertical scaling upgrades one machine (hits hardware ceilings). Horizontal scaling adds servers behind a Load Balancer (Nginx/ALB) using round-robin, least-connections, or consistent hashing.\n\n"
            "CACHING & CDNs:\n"
            "Serve static assets (images, JS/CSS, video) from a CDN close to users. Cache hot DB reads in Redis/Memcached using Cache-Aside (app reads cache -> on miss reads DB -> writes cache with TTL). "
            "Watch cache stampede (many requests miss simultaneously), stale reads, and eviction policies (LRU/LFU).\n\n"
            "DATABASE SCALING:\n"
            "Read replicas handle heavy SELECT traffic while one primary takes writes (watch replication lag!). "
            "Sharding horizontally splits rows across databases by a shard key (e.g., user_id)—solves massive storage/write volume but complicates cross-shard JOINs and transactions.\n\n"
            "ASYNC QUEUES & CAP:\n"
            "Message queues (Kafka, RabbitMQ, SQS) decouple slow jobs (emails, video transcoding, AI parsing) so APIs reply immediately and absorb traffic spikes. "
            "CAP theorem: when a network Partition occurs, choose Consistency (reject/wait so nodes agree) or Availability (respond with potentially stale data)."
        ),
        "keyterms": "load balancer, Redis, cache-aside, CDN, replication, sharding, message queue, CAP theorem, TTL",
        "sample_doubts": [
            "Explain replication vs sharding like managing a busy restaurant chain.",
            "What happens during a cache stampede and how do you stop it?",
            "Why does a video-upload API put work into a queue instead of processing synchronously?",
        ],
        "flashcards": [
            {"q": "What is the Cache-Aside pattern?", "a": "Check cache first; on a miss, fetch from the database, store the result in cache with a TTL, and return it."},
            {"q": "Replication vs Sharding?", "a": "Replication copies the same dataset to multiple nodes (read scaling/HA); sharding partitions rows across nodes (write/storage scaling)."},
            {"q": "In CAP theorem, what forces the choice between C and A?", "a": "A network partition (P)—since partitions happen in distributed systems, you choose consistency or availability when nodes cannot talk."},
        ],
    },
    "LLMs, Tokens & Prompting": {
        "category": "AI, RAG & Agents",
        "level": "Beginner",
        "read_time": "4 min",
        "summary": "Next-token prediction, tokenization, temperature vs top-p, system prompts, structured JSON output, and hallucinations.",
        "cheat_lines": [
            "LLMs predict tokens, not whole words—Indian scripts can cost more tokens per word than English.",
            "Lower temperature makes outputs focused/deterministic; higher makes them creative.",
            "Grounding with verified context reduces—not eliminates—hallucinations.",
        ],
        "notes": (
            "HOW LLMs GENERATE TEXT:\n"
            "Transformer LLMs break input into tokens (subwords via BPE/SentencePiece), convert them to vectors, use self-attention to weigh relationships across the context window, and predict probability distributions for the next token iteratively.\n\n"
            "KEY CONTROLS:\n"
            "- System prompt: defines role, tone, constraints, and refusal rules.\n"
            "- Context window: max input + output tokens per call (exceeding it truncates/drops info).\n"
            "- Temperature (0.0–1.0+): scales probability flatness. Use 0.0–0.3 for extraction/JSON/grading; 0.6–0.9 for brainstorming/personas.\n"
            "- max_tokens: caps output length—on reasoning models, thinking tokens often share this budget!\n\n"
            "PROMPT ENGINEERING THAT WORKS:\n"
            "Give clear criteria, few-shot examples (input -> desired output), structured output schemas (JSON), and explicit fallback behavior ('If not in the notes, say you don't know'). "
            "Because LLMs optimize plausibility rather than truth checking, they hallucinate confident falsehoods when lacking context—always verify high-stakes facts."
        ),
        "keyterms": "token, context window, temperature, top_p, self-attention, system prompt, few-shot, hallucination, JSON",
        "sample_doubts": [
            "Why did my reasoning model return None when max_tokens was only 300?",
            "Why should grading prompts use low temperature while personas use higher?",
            "Why do LLMs sometimes invent plausible-sounding citations?",
        ],
        "flashcards": [
            {"q": "What is a token in an LLM?", "a": "A subword chunk (characters, word piece, or punctuation) that the model reads and generates—often more tokens per word in Indic scripts."},
            {"q": "Best temperature setting for structured JSON extraction?", "a": "Low temperature (around 0.0 to 0.2) to keep formatting predictable and minimize randomness."},
            {"q": "Why do reasoning models sometimes return empty visible text?", "a": "Internal reasoning tokens can consume the entire max_tokens budget before visible output starts."},
        ],
    },
    "RAG & Vector Databases": {
        "category": "AI, RAG & Agents",
        "level": "Intermediate",
        "read_time": "5 min",
        "summary": "Chunking, embeddings, cosine similarity, hybrid keyword+vector search, reranking, and fixing bad retrieval.",
        "cheat_lines": [
            "RAG fixes 'model doesn't know my private/fresh docs' without retraining weights.",
            "Bad chunking breaks RAG more often than the LLM choice does.",
            "Hybrid search (BM25 + dense vectors) beats pure vectors on exact codes & IDs.",
        ],
        "notes": (
            "WHY RAG:\n"
            "Retrieval-Augmented Generation fetches relevant slices from your own PDFs, databases, or tickets at query time and places them in the prompt—cutting hallucinations and keeping data fresh without expensive fine-tuning.\n\n"
            "INGESTION PIPELINE:\n"
            "1) Parse documents cleanly (OCR/Markdown preserves tables & headings, e.g., Document AI).\n"
            "2) Chunk text into overlapping pieces (e.g., 300–800 tokens with ~15% overlap) so sentences don't lose context at boundaries.\n"
            "3) Embed each chunk into a dense numeric vector using an embedding model.\n"
            "4) Store vectors + original text + metadata (source, page, language) in a vector index (MongoDB Atlas Vector Search, pgvector, Qdrant, FAISS).\n\n"
            "QUERY & IMPROVEMENT:\n"
            "Embed the user query -> retrieve top-k nearest chunks (cosine similarity) -> optionally combine with keyword/BM25 search (hybrid) -> rerank top 20 down to top 4–5 -> generate a grounded answer with citations.\n\n"
            "COMMON TRAPS:\n"
            "Pure semantic search misses exact error codes, model numbers, or names (hybrid search fixes this). "
            "Tiny chunks lose context; huge chunks dilute similarity and waste prompt tokens. Always evaluate retrieval recall separately from generation quality."
        ),
        "keyterms": "RAG, embedding, chunking, overlap, cosine similarity, vector database, BM25, hybrid search, reranker",
        "sample_doubts": [
            "Why do we need chunk overlap when splitting a PDF?",
            "Why does pure vector search struggle with exact error codes like ERR_402?",
            "When should I pick RAG vs fine-tuning?",
        ],
        "flashcards": [
            {"q": "What does an embedding model output?", "a": "A dense fixed-length numeric vector where semantically similar text lands close together in vector space."},
            {"q": "Why combine BM25 keyword search with vector search?", "a": "Vectors capture meaning/synonyms while BM25 nails exact identifiers, codes, and rare proper nouns."},
            {"q": "What is the role of a reranker in RAG?", "a": "It scores the initial top-k candidates more carefully using cross-attention so only the sharpest 3–5 chunks enter the LLM prompt."},
        ],
    },
    "AI Agents & Tool Calling": {
        "category": "AI, RAG & Agents",
        "level": "Intermediate",
        "read_time": "5 min",
        "summary": "ReAct loops, tool schemas, short vs long-term memory, human-in-the-loop approvals, and preventing runaway loops.",
        "cheat_lines": [
            "Workflows follow fixed code paths; agents let the LLM pick the next step/tool.",
            "Always cap max iterations, timeouts, and validate tool arguments strictly.",
            "Require human confirmation before destructive or money-moving actions.",
        ],
        "notes": (
            "WORKFLOW VS AGENT:\n"
            "A deterministic workflow runs predefined steps (A -> B -> C). An AI agent wraps an LLM in a loop: it reasons about the goal, selects a tool with structured arguments, observes the tool output, and repeats until finished (the ReAct pattern: Reason -> Act -> Observe).\n\n"
            "BUILDING BLOCKS:\n"
            "- Tools: typed functions with crisp descriptions and JSON schemas (search, SQL read, send email, calendar lookup).\n"
            "- Memory: short-term (current conversation window) vs long-term (DB/vector store for preferences and past facts).\n"
            "- Planning & Routing: classify intent first with a fast System-1 decision model (like Sarvam Prism) before calling expensive heavy models.\n"
            "- Guardrails: input validation, read-only DB credentials, max step limit (e.g., 6 steps), and human-in-the-loop approval for deletes, sends, or payments.\n\n"
            "COMMON TRAPS:\n"
            "Giving an agent 40 overlapping tools confuses selection—keep toolsets small and crisp. "
            "Returning raw 50KB JSON tool dumps clogs context; summarize or filter fields before feeding results back to the LLM."
        ),
        "keyterms": "ReAct, tool calling, JSON schema, agent loop, memory, guardrails, human-in-the-loop, routing, System-1",
        "sample_doubts": [
            "When is a plain Python if/else workflow better than an AI agent?",
            "Why should destructive tools require human-in-the-loop confirmation?",
            "How does pairing a fast decision model with a big LLM save cost?",
        ],
        "flashcards": [
            {"q": "What are the three repeating phases in a ReAct loop?", "a": "Thought/Reason (decide what to do), Action (call a tool), and Observation (read the tool result)."},
            {"q": "Why cap max_steps in an agent loop?", "a": "To stop infinite retry loops that burn API credits and hang the user's request when a tool keeps failing."},
            {"q": "How do you prevent an agent from passing bad args to a tool?", "a": "Enforce strict JSON schema validation (e.g., Pydantic) and give explicit descriptions and enum values."},
        ],
    },
    "IoT: MQTT vs HTTP & Edge": {
        "category": "IoT & Hardware",
        "level": "Beginner",
        "read_time": "4 min",
        "summary": "Pub/sub brokers, topics & wildcards, QoS 0/1/2, retained messages, Last Will, and battery-friendly telemetry.",
        "cheat_lines": [
            "MQTT uses tiny packet headers over persistent TCP—ideal for flaky/low-power links.",
            "QoS 0 = fast/lossy, QoS 1 = at least once (dupes possible), QoS 2 = exactly once (slowest).",
            "Wildcards: '+' matches one topic level; '#' matches all remaining levels.",
        ],
        "notes": (
            "MQTT VS HTTP:\n"
            "HTTP is client-server request-response with larger headers—great for web UIs, firmware downloads, and rare calls. "
            "MQTT is a lightweight publish-subscribe protocol over TCP built for constrained IoT sensors and unstable cellular/Wi-Fi networks. "
            "Devices never talk directly to each other: publishers send data to named topics on a Broker (e.g., Mosquitto, EMQX), and subscribers receive pushed messages instantly.\n\n"
            "TOPICS, WILDCARDS & QoS:\n"
            "Topics are slash-separated hierarchies like home/kitchen/temp. '+' matches one single level (home/+/temp); '#' matches multi-level suffixes (home/#). "
            "QoS 0 (at most once, fire-and-forget for frequent temp ticks); QoS 1 (at least once with PUBACK—handle duplicates idempotently!); QoS 2 (exactly once via 4-step handshake—highest latency).\n\n"
            "POWER FEATURES:\n"
            "- Retained Message: broker stores the last value so newly connected dashboards display state immediately.\n"
            "- Last Will & Testament (LWT): pre-registered offline message the broker broadcasts if a device disconnects unexpectedly.\n"
            "- Keep-Alive + TLS (port 8883) protect connections and detect silent drops."
        ),
        "keyterms": "MQTT, HTTP, broker, publish, subscribe, QoS, wildcard, retained message, LWT, TLS 8883, TCP",
        "sample_doubts": [
            "If my sensor sends duplicate packets on QoS 1, is that a bug or expected?",
            "How does Last Will & Testament detect a dead smart plug?",
            "Compare '+' vs '#' wildcards with a smart-home topic example.",
        ],
        "flashcards": [
            {"q": "Which MQTT wildcard matches multiple nested levels?", "a": "'#' (multi-level wildcard, placed only at the end). '+' matches just one single level."},
            {"q": "When is QoS 0 totally fine to use?", "a": "High-frequency non-critical telemetry (like room temperature every 2 seconds) where missing one reading doesn't matter."},
            {"q": "What does a Retained Message solve?", "a": "New subscribers immediately get the latest known value (e.g., door OPEN/CLOSED) instead of waiting for the next sensor publish."},
        ],
    },
    "Microcontrollers & Serial Buses": {
        "category": "IoT & Hardware",
        "level": "Intermediate",
        "read_time": "5 min",
        "summary": "GPIO, PWM, ADC, switch debouncing, pull-up resistors, and choosing UART vs I2C vs SPI for sensor wiring.",
        "cheat_lines": [
            "UART = 2 wires point-to-point; I2C = 2 wires multi-device addressed; SPI = 4 wires fastest.",
            "Floating digital input pins pick up random noise—always use pull-up or pull-down resistors.",
            "ESP32 runs 3.3V logic—never wire raw 5V TX directly into a 3.3V RX pin.",
        ],
        "notes": (
            "PIN FUNDAMENTALS:\n"
            "- GPIO: digital HIGH/LOW. Never leave button inputs floating—enable internal pull-up (reads HIGH idle, LOW pressed) or pull-down.\n"
            "- Debouncing: mechanical buttons bounce HIGH/LOW for 5–20 ms; wait briefly in software before registering one press.\n"
            "- PWM: rapid ON/OFF duty cycle simulating analog brightness (LEDs) or motor/servo speed.\n"
            "- ADC: converts continuous analog voltage (e.g., potentiometer, soil sensor) into discrete numbers (10-bit = 0–1023, 12-bit = 0–4095).\n\n"
            "UART VS I2C VS SPI:\n"
            "- UART (TX/RX, async): no clock wire, both sides must match baud rate (e.g., 115200). Simple point-to-point (GPS, USB-serial debug).\n"
            "- I2C (SDA/SCL, sync): only 2 wires shared by dozens of sensors using 7-bit addresses (needs pull-up resistors). Great for OLEDs, BME280, RTCs.\n"
            "- SPI (MOSI/MISO/SCK/CS, sync): fastest full-duplex bus (SD cards, TFT screens), uses one extra Chip Select wire per peripheral.\n\n"
            "HARDWARE GOTCHA:\n"
            "Always share a common GND wire between boards and step down 5V signals with a voltage divider or level shifter before entering 3.3V MCUs."
        ),
        "keyterms": "GPIO, PWM, ADC, pull-up, debounce, UART, I2C, SPI, baud rate, SDA, SCL, Chip Select, level shifter",
        "sample_doubts": [
            "Why do two boards talking over UART or I2C stop working without a shared GND?",
            "Why do mechanical buttons trigger 5 fake presses from one click?",
            "When should I pick SPI instead of I2C for a display?",
        ],
        "flashcards": [
            {"q": "Which serial bus needs no clock line and matches baud rates?", "a": "UART (Universal Asynchronous Receiver-Transmitter), using TX and RX lines."},
            {"q": "Why does I2C only need 2 wires for many sensors?", "a": "Every slave device has a unique 7-bit address on the shared SDA/SCL bus."},
            {"q": "What is the purpose of a pull-up resistor on a button pin?", "a": "It holds the input cleanly at a defined HIGH voltage when idle so electrical noise doesn't cause random toggles."},
        ],
    },
    "OS & Networking Essentials": {
        "category": "Core CS",
        "level": "Beginner",
        "read_time": "5 min",
        "summary": "Processes vs threads, deadlock conditions, DNS lookup, TCP 3-way handshake vs UDP, and what HTTPS/TLS secures.",
        "cheat_lines": [
            "Processes have isolated memory; threads share memory within one process.",
            "TCP guarantees ordered, reliable delivery (SYN -> SYN-ACK -> ACK); UDP favors low latency.",
            "TLS/HTTPS encrypts data AND verifies server identity via certificates.",
        ],
        "notes": (
            "OPERATING SYSTEMS:\n"
            "A process owns its own virtual address space, file descriptors, and OS isolation. Threads inside one process share heap memory (fast communication, lighter context switch), so shared writes need locks/mutexes to prevent race conditions. "
            "Deadlock requires all four Coffman conditions: Mutual Exclusion, Hold and Wait, No Preemption, and Circular Wait—breaking any one stops deadlocks.\n\n"
            "WHAT HAPPENS WHEN YOU OPEN A URL:\n"
            "1) DNS resolves domain name -> IP address (browser/OS/resolver cache first).\n"
            "2) TCP 3-way handshake (SYN, SYN-ACK, ACK) establishes a reliable byte stream (UDP skips this for voice, gaming, DNS).\n"
            "3) TLS handshake validates the server's X.509 certificate and negotiates symmetric session keys via asymmetric crypto.\n"
            "4) Browser sends HTTP GET, receives HTML/CSS/JS, parses DOM, and renders.\n\n"
            "PRACTICAL TAKEAWAY:\n"
            "Packets lost on TCP trigger retransmissions (head-of-line blocking). HTTP/3 runs over QUIC (UDP) to reduce handshake latency and avoid blocking unrelated streams."
        ),
        "keyterms": "process, thread, mutex, deadlock, DNS, TCP, UDP, SYN-ACK, TLS, HTTPS, QUIC, HTTP/3",
        "sample_doubts": [
            "Why does a crash in one thread often crash the whole process?",
            "Why do video calls prefer UDP over TCP?",
            "Walk through what happens in the 200ms after I hit Enter on a URL.",
        ],
        "flashcards": [
            {"q": "Key memory difference between processes and threads?", "a": "Processes have separate isolated address spaces; threads inside one process share memory and globals."},
            {"q": "What are the 3 packets in a TCP handshake?", "a": "Client sends SYN -> Server replies SYN-ACK -> Client sends ACK."},
            {"q": "How does TLS combine asymmetric and symmetric encryption?", "a": "It uses slower asymmetric crypto to securely verify identity and exchange keys, then switches to fast symmetric crypto for bulk traffic."},
        ],
    },
    "Tech Interviews & STAR Stories": {
        "category": "Career & Life",
        "level": "Beginner",
        "read_time": "4 min",
        "summary": "Frame crisp STAR behavioral answers, think aloud in technical interviews, and handle 'I don't know' with confidence.",
        "cheat_lines": [
            "Spend ~10% on Situation, ~20% on Task, ~50% on Action ('I', not 'we'), ~20% on Result.",
            "Always clarify constraints and edge cases before coding or pitching architecture.",
            "Saying 'Here is how I'd narrow it down' beats bluffing an answer you don't know.",
        ],
        "notes": (
            "STAR FRAMEWORK FOR BEHAVIORAL ROUNDS:\n"
            "- Situation: 1–2 crisp sentences setting the stakes.\n"
            "- Task: what YOU were responsible for.\n"
            "- Action: the concrete steps, trade-offs, and tools YOU chose (use 'I' for your specific slice, never hide behind 'we').\n"
            "- Result: measurable impact (latency cut 40%, 0 downtime, bugs down) + one sentence on what you'd do differently next time.\n\n"
            "TECHNICAL & VIVA HABITS:\n"
            "1) Restate the prompt and ask 2 clarifying questions (scale, inputs, edge cases). "
            "2) Pitch a working brute-force approach first, state Big-O, then optimize. "
            "3) Dry-run with a tiny edge case (empty input, single element, negative numbers) before declaring done. "
            "4) When stuck, voice the exact two hypotheses you're choosing between—interviewers grade reasoning process, not memorized trivia."
        ),
        "keyterms": "STAR, Situation, Task, Action, Result, edge case, trade-off, brute force, clarifying questions",
        "sample_doubts": [
            "How do I talk about a team project without sounding like I took everyone's credit?",
            "What should I say in the first 30 seconds if I blank on a question?",
            "Give me an example of quantifying a college project result.",
        ],
        "flashcards": [
            {"q": "Which part of STAR should take the most speaking time?", "a": "Action (roughly half your answer), highlighting your specific decisions, debugging, and trade-offs."},
            {"q": "What should you do right before jumping into code in an interview?", "a": "Clarify input constraints and edge cases, then briefly explain your plan and complexity."},
            {"q": "Good recovery when you genuinely don't know a specific fact?", "a": "Admit it calmly, anchor to related fundamentals you do know, and explain how you would verify it."},
        ],
    },
    "Personal Finance & Compounding": {
        "category": "Career & Life",
        "level": "Beginner",
        "read_time": "4 min",
        "summary": "50/30/20 budgeting, emergency funds, inflation vs real returns, index SIPs, compounding, and avoiding debt traps.",
        "cheat_lines": [
            "Real return ≈ nominal return minus inflation (6% FD with 6% inflation is ~0% real growth).",
            "Build a liquid emergency fund (3–6 months of essentials) BEFORE chasing high-risk returns.",
            "Rule of 72: 72 ÷ annual return % ≈ years to double your money.",
        ],
        "notes": (
            "FOUNDATION FIRST:\n"
            "The 50/30/20 rule is a simple baseline: 50% needs (rent, food, utilities, transport), 30% wants (dining, hobbies, upgrades), 20% savings & investments. "
            "Before investing aggressively, park 3–6 months of essential expenses in a safe, liquid account (savings/liquid fund) so emergencies never force you to sell investments at a loss or swipe high-interest credit.\n\n"
            "COMPOUNDING & INFLATION:\n"
            "Compound growth earns returns on past returns—time invested matters more than timing the market. Use the Rule of 72: at 12%/yr, money doubles roughly every 6 years (72 / 12). "
            "Always subtract inflation to judge purchasing power: earning 6% when prices rise 6% leaves wealth flat.\n\n"
            "DIVERSIFICATION & DEBT:\n"
            "Broad low-cost index funds spread risk across dozens/hundreds of companies instead of betting on one tip; SIPs (systematic monthly investing) automate discipline and average purchase cost. "
            "Pay off high-interest debt (credit card revolving ~30–40%+ APR) immediately before investing—clearing 36% debt equals a guaranteed 36% risk-free save."
        ),
        "keyterms": "50/30/20, emergency fund, compounding, Rule of 72, inflation, real return, SIP, index fund, APR",
        "sample_doubts": [
            "Why is paying off credit-card debt better than putting that cash into an index fund?",
            "Explain inflation vs real return with a simple chai-price example.",
            "Why does starting 5 years earlier beat investing twice as much later?",
        ],
        "flashcards": [
            {"q": "What is the Rule of 72?", "a": "Divide 72 by the annual return percentage to approximate how many years it takes for money to double."},
            {"q": "How big should an emergency fund typically be?", "a": "3 to 6 months of essential living expenses kept in safe, quickly accessible cash or liquid funds."},
            {"q": "What is 'real return'?", "a": "Your investment return after accounting for inflation—showing true gain in buying power."},
        ],
    },
}


def get_categories() -> list[str]:
    seen = []
    for p in STARTER_PACKS.values():
        cat = p["category"]
        if cat not in seen:
            seen.append(cat)
    return seen