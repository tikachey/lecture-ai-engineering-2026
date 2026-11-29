# 第6回 解答

## 演習

<!-- [tool call] の行は、表示された行をそのまま貼り付けてください。終わらなかった STEP は、空欄のままでかまいません。 -->

- STEP 1 のツールの名前：glossary_search_glossary
- STEP 2 の [tool call]：glossary_search_glossary({'query': '3レベル'})
- STEP 3 の [tool call]：fetch_fetch({'url': 'https://modelcontextprotocol.io/'})
- STEP 4 の [tool call]：aws_aws___search_documentation({'search_phrase': 'Amazon S3 バージョニング 概要'}) → aws_aws___search_documentation({'search_phrase': '"Versioning" Amazon S3 overview what is it', 'topics': ['general']})
- 気づき・疑問：
  - Codespaces ではなく手元の PC（Windows・`uv run`）で実行した。実行ログは `lectures/06/runs/` に置いた
  - STEP 1 の 2 つの一覧は、名前・説明文・引数が同じ形で並んでいた。MCP のツールは `glossary_` が付くので、どのサーバーのツールかが名前で分かる
  - STEP 3 の `fetch_fetch` の説明文には「もともとインターネットにアクセスできなかったが、このツールでできるようになった」とモデルに向けた英文が入っていた。サーバーの作者が書いた文がそのままモデルへの指示になるので、足す前に説明文も読んでおく必要があると感じた
  - STEP 4 では `aws` を足すとツールが 2 個から 7 個に増え、入力トークンも STEP 2 の 715 から 11,102 に増えた（説明文と検索結果が長いため）。サーバーを足すほど、毎回の入力が重くなる
  - 手元の PC では、IPv6 経由だと AWS のサーバーとの TLS 接続が切られて「MCP サーバーに接続できませんでした」となった。IPv4 で名前解決するように実行時だけ切り替えると接続できた（リポジトリのコードは変えていない）

## 宿題

<!-- 基礎・実装・発展のどれか1つに取り組めば完了です。 -->

- 取り組んだレベル：基礎
- やったこと：
  - `app/mcp_server.py` の TODO の下に `server.tool()(tools.get_lecture_summary)` の 1 行を書き足した。`git status` で、変更されたのが `app/mcp_server.py` だけであることを確かめた（`app/mcp_servers.json` と `app/mcp_agent.py` は演習のまま）
  - `--list-tools` で一覧を見たあと、「第2回では何を学びますか？」を `--trace` 付きで質問した
  - 比べるために、書き足す前のサーバーでも同じ質問を 1 回流した
  - `uv run pytest -q` を実行した
  - 実行ログは `lectures/06/runs/10_hw_git_status.txt`〜`14_hw_pytest.txt`
- 結果：
  - 一覧のツールが 7 個から 8 個に増え、`glossary_get_lecture_summary`（説明文「指定した回（1始まりの整数）の講義の要点を返す。」、引数 `lecture` は integer）が `glossary_search_glossary` の次に並んだ
  - 書き足したあと：`[tool call] glossary_get_lecture_summary({'lecture': 2})`。「第2回 ファインチューニングとLoRA」の要点を読み、事前学習とファインチューニングの違い、SFT、PEFT と LoRA（QLoRA との違いを含む）、Colab の演習の 4 点で答えた（入力 5,942 / 出力 282 tokens・モデル応答 2 回）
  - 書き足す前：`[tool call] glossary_search_glossary({'query': '第2回'})`。用語集から第2回の用語（LoRA など）を拾い、LoRA・QLoRA・PEFT の説明だけで答えた。SFT や演習の内容は出てこなかった（入力 5,487 / 出力 144 tokens・モデル応答 2 回）
  - `uv run pytest -q`：21 passed
- 気づき・疑問：
  - エージェントのコードと設定を変えなくても、サーバーで 1 行公開しただけで、次の起動からモデルが新しいツールを選んで使った。「第3回では何を学ぶ？」という docstring の例がそのまま質問と重なるので、モデルが迷わず選べたのだと思う
  - ツールがない状態でも、モデルは用語集を「第2回」で検索して、それらしい答えを作っていた。答えが間違いではないぶん、回の内容の一部しか拾えていないことに気づきにくい
  - 質問は短いのに入力が約 5,500 tokens あるのは、演習で足した fetch と aws の 7 個のツールの説明文が毎回モデルに渡るためと思われる（glossary だけの STEP 2 は 715 tokens）。サーバーを足すときは、使わないツールまで毎回入力に入ることも考えて選びたい
