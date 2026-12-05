# 第7回 解答

## 演習

<!-- アカウント ID・メールアドレス・トークン・パスワード・画面の URL は書かないでください。`aws sts get-caller-identity` の `Arn` にはメールアドレスが含まれるので貼りません。plan は、problem.md の STEP 3 の手順 5 のコマンド（`terraform show -no-color day7.tfplan | sed ...`）の結果から貼ります。終わらなかった STEP は、空欄のままでかまいません。 -->

- STEP 3 の plan の最後の行：`Plan: 36 to add, 0 to change, 0 to destroy.`
- STEP 3 の plan のうち、`aws_lambda_function.chat` のブロック（`# aws_lambda_function.chat will be created` の行から、対応する `}` まで）：

```text
  # aws_lambda_function.chat will be created
  + resource "aws_lambda_function" "chat" {
      + architectures                  = (known after apply)
      + arn                            = (known after apply)
      + code_sha256                    = (known after apply)
      + filename                       = "./.build/chat_lambda.zip"
      + function_name                  = "simplechat-chat"
      + handler                        = "index.lambda_handler"
      + id                             = (known after apply)
      + invoke_arn                     = (known after apply)
      + last_modified                  = (known after apply)
      + memory_size                    = 128
      + package_type                   = "Zip"
      + publish                        = false
      + qualified_arn                  = (known after apply)
      + qualified_invoke_arn           = (known after apply)
      + region                         = "us-east-1"
      + reserved_concurrent_executions = -1
      + response_streaming_invoke_arn  = (known after apply)
      + role                           = (known after apply)
      + runtime                        = "python3.14"
      + signing_job_arn                = (known after apply)
      + signing_profile_version_arn    = (known after apply)
      + skip_destroy                   = false
      + source_code_hash               = "97za2F2JQ5p2DkQFhVZZKgsRebHPG5rElraaqnXIPoM="
      + source_code_size               = (known after apply)
      + tags_all                       = {
          + "Environment" = "Dev"
          + "ManagedBy"   = "Terraform"
          + "Project"     = "simplechat"
        }
      + timeout                        = 30
      + version                        = (known after apply)

      + environment {
          + variables = {
              + "MODEL_ID"                = "us.amazon.nova-lite-v1:0"
              + "SHARED_BEDROCK_ROLE_ARN" = "arn:aws:iam::<ACCOUNT_ID>:role/simplechat-shared-bedrock"
            }
        }

      + ephemeral_storage (known after apply)

      + logging_config (known after apply)

      + tracing_config (known after apply)
    }
```

- STEP 4 の apply の最後の行：`Apply complete! Resources: 36 added, 0 changed, 0 destroyed.`
- STEP 4 の `cloudfront_distribution_id`：`E3DLRMN7WN775B`
- STEP 5 のログイン前の API の結果（`curl` の 1 行目）：`HTTP/1.1 401 Unauthorized`
- STEP 5 の Lambda のログ（STEP 5 の手順 7 のコマンドで表示された行）：

```text
2026-12-05T10:10:54.687000+00:00 2026/12/05/[$LATEST]4dc0c773f1354e2f9f156070fdf922b9 Using model: us.amazon.nova-lite-v1:0
2026-12-05T10:10:55.719000+00:00 2026/12/05/[$LATEST]4dc0c773f1354e2f9f156070fdf922b9 Bedrock response: {"output": {"message": {"content": [{"text": "サーバーレスとは、開発者がアプリケーションのバックエンドのインフラストラクチャを管理することなく、クラウドプロバイダーが動的にリソースを割り当てるコンピューティングモデルです。実行環境は自動でスケールし、利用料金はリソースの実際の使用量に応じて請求されます。開発者はコードに集中し、サーバーの管理や運用は不要です。"}], "role": "assistant"}}, "stopReason": "end_turn", "usage": {"inputTokens": 14, "outputTokens": 95, "totalTokens": 109, "cacheReadInputTokenCount": 0, "cacheWriteInputTokenCount": 0}}
2026-12-05T10:10:55.729000+00:00 2026/12/05/[$LATEST]4dc0c773f1354e2f9f156070fdf922b9 REPORT RequestId: 01c54cd3-2658-4c71-bca1-768cd9b033f5	Duration: 2876.72 ms	Billed Duration: 3245 ms	Memory Size: 128 MB	Max Memory Used: 90 MB	Init Duration: 367.96 ms
```

- 気づき・疑問：
  - 自分のアカウントの Bedrock がそのまま使えた。STEP 1 の `converse` で回答が返り、Lambda のログにも共有の Bedrock への切り替え（`Switching to the shared Bedrock role`）の行は出なかった
  - plan は件数のほかに、Lambda に付く権限が `bedrock:InvokeModel`・`bedrock:InvokeModelWithResponseStream` と共有ロールの `sts:AssumeRole` だけであること、作成（`+`）だけで削除・置き換えがないこと、`allowed_account_ids` に自分のアカウントを入れて実行先が固定されていることを見てから apply した
  - 画面からの最初の質問は `Duration` が 2,876.72 ms（`Init Duration` 367.96 ms は別）で、そのあと同じ質問を `aws lambda invoke` で送ると 0.70〜0.86 秒だった。`bedrock_client` は最初の呼び出しのときに handler の中で作るので、クライアントの準備と Bedrock への最初の接続が 1 回目の `Duration` に入るのだと思う
  - ログイン前の `curl` は API Gateway（Cognito のオーソライザー）が 401 を返し、Lambda のログには何も出なかった。認証の確認が Lambda より手前で済んでいる
  - 演習は Codespaces ではなく手元の Windows（Git Bash）で行った。この PC では IPv6 だと Terraform の provider の配布元への接続が切られたため、provider を IPv4 で取得して SHA256 を確かめ、ローカルのミラーから入れた（`.terraform.lock.hcl` は変わらなかった）。Git Bash では `aws logs tail "/aws/lambda/..."` の引数がファイルのパスに書き換えられるので、`MSYS_NO_PATHCONV=1` を付けて実行した

## 宿題

<!-- 基礎・実装・発展1・発展2の順に進め、できたところまで書いて提出します。 -->

- どこまで進んだか：実装
- やったこと：
  - 基礎：演習の STEP 5 までを終え、動作・公開範囲・構成・月額試算を記録した
  - 実装：`terraform.tfvars` の `model_id` を `us.amazon.nova-lite-v1:0` から `us.amazon.nova-micro-v1:0` に変え、plan の差分を読んでから apply し、同じ質問を変更の前後で 3 回ずつ送って比べた。そのあと元に戻した
- 基礎の記録（動作・公開範囲・構成・月額試算。実装・発展1・発展2 は下の欄に書きます）：
  - **動作**：2026-12-05 19:10:54（JST）に画面から「サーバーレスとは何ですか？3行で教えてください。」を送った。モデル `us.amazon.nova-lite-v1:0`、入力 14 / 出力 95 tokens、`stopReason` は `end_turn`、`Duration` 2,876.72 ms（`Billed Duration` 3,245 ms・`Init Duration` 367.96 ms・メモリ使用 90 MB / 128 MB）。同じ質問を `aws lambda invoke` で 3 回送ると、出力 80 / 71 / 96 tokens、`Duration` 741.90 / 704.69 / 859.82 ms だった
  - **公開範囲**：
    - 画面の URL（CloudFront）は誰でも開ける（HTTP は HTTPS に転送）。画面のファイルを置いた S3 は一般公開を禁止しており、CloudFront（OAC）からだけ読める。S3 の URL を直接開くと 403 だった
    - API（API Gateway の `POST /chat`）は Cognito のトークンがないと 401 で、Lambda まで届かない。認証なしで通るのは CORS の事前確認（`OPTIONS`）だけ
    - サインアップはできない。ユーザープールは管理者だけがユーザーを作れる設定（`AllowAdminCreateUserOnly` が `True`）で、画面に Create Account もない。ログインできるのは `allowed_emails` に書いた 1 アドレスだけで、Terraform（`aws_cognito_user`）が作り、仮パスワードをメールで送る
    - ログインしないとできないのは、質問を送って回答を得ること（Bedrock の呼び出し）。画面を開くことまではできる
  - **構成**（`terraform state list` の 44 行のうち、管理するリソースは 36 個。残り 8 行は `data` の読み取り）：

    | 役割 | 対応するリソース |
    |---|---|
    | 画面の配信（CDN） | `aws_cloudfront_distribution.website`、`aws_cloudfront_origin_access_control.website` |
    | 画面ファイルの保存 | `aws_s3_bucket.website`、`aws_s3_bucket_policy.website`、`aws_s3_bucket_public_access_block.website`、`aws_s3_bucket_cors_configuration.website`、`aws_s3_object.index_html`、`aws_s3_object.config_js`、`aws_s3_object.frontend["assets/…"]`（js・css の 2 個） |
    | 利用者の認証 | `aws_cognito_user_pool.chatbot`、`aws_cognito_user_pool_client.chatbot`、`aws_cognito_user.allowed[0]`、`aws_api_gateway_authorizer.cognito` |
    | API の入口 | `aws_api_gateway_rest_api.chatbot`、`aws_api_gateway_resource.chat`、`aws_api_gateway_method`（`chat_post`・`options` 2 個）、`aws_api_gateway_integration`（同 3 個）、`aws_api_gateway_method_response`・`aws_api_gateway_integration_response`（`options` 各 2 個）、`aws_api_gateway_gateway_response.cors`（4XX・5XX）、`aws_api_gateway_deployment.chatbot`、`aws_api_gateway_stage.prod`、`aws_lambda_permission.api_gateway` |
    | アプリの処理 | `aws_lambda_function.chat`、`aws_iam_role.chat_lambda`、`aws_iam_role_policy_attachment.chat_lambda_basic` |
    | 回答の生成 | `aws_iam_role_policy.chat_lambda_bedrock`（Bedrock を呼ぶ権限）と、Lambda の環境変数 `MODEL_ID` |
    | ログ | `aws_cloudwatch_log_group.chat_lambda`（保持 7 日） |
    | state の保存 | Terraform の管理外。`setup-state-bucket.sh` が作った S3 バケット |

  - **月額試算**：
    - 前提：利用者 100 人 × 1 日 10 回 × 20 日 = 20,000 回／月。画面を開くのは 1 人 1 日 1 回（2,000 回／月）
    - 1 回あたりのトークン数：実測（1 問 1 答）は入力 14・出力 71〜96（平均 86）。会話を続けると履歴が入力に積み上がるので、入力 1,000・出力 300 の場合も計算した
    - 単価（us-east-1、無料利用枠を引く前）：Amazon Nova Lite は入力 $0.06・出力 $0.24（100 万トークンあたり）。Bedrock の料金ページはモデルの表が動的に表示されて読み取れなかったため、AWS の公開価格表（Price List、2026-12-04 公開の us-east-1 版）で `USE1-NovaLite-input-tokens` $0.00006／1K tokens・`USE1-NovaLite-output-tokens` $0.00024／1K tokens を確かめた（講義資料 p.95 の値と同じ）。ほかのサービスの単価も同じ価格表から取った
    - 推論の月額 = 20,000 ×（14 × 0.06 ＋ 86 × 0.24）÷ 1,000,000 = **約 $0.43**（入力 0.28M・出力 1.72M tokens）。会話を続ける想定では 20,000 ×（1,000 × 0.06 ＋ 300 × 0.24）÷ 1,000,000 = **約 $2.64**

    | 課金対象 | 利用量の仮定 | 単価 | 月額 |
    |---|---|---|---|
    | Bedrock（Nova Lite） | 上の計算 | 入力 $0.06・出力 $0.24／100 万 tokens | $0.43（会話想定 $2.64） |
    | Lambda | 20,000 回、128 MB × 1 秒 = 2,500 GB-秒 | $0.20／100 万回、$0.0000166667／GB-秒 | $0.05 |
    | API Gateway（REST） | `POST` 20,000 回＋CORS の `OPTIONS` 最大 20,000 回 | $3.50／100 万回 | $0.14 |
    | CloudFront（日本から） | 2,000 回 × 4 ファイル = 8,000 リクエスト、約 0.5 GB（圧縮後 1 回約 250 KB） | HTTPS $0.012／1 万、転送 $0.114／GB | $0.07 |
    | CloudWatch Logs | 1 回約 2 KB × 20,000 = 約 0.04 GB | 取り込み $0.50／GB | $0.02 |
    | Cognito（Essentials） | 100 MAU | $0.015／MAU | $1.50 |
    | S3 | 画面のファイル約 1.1 MB と state | — | $0.01 未満 |
    | **合計** | | | **約 $2.2**（会話想定 約 $4.4） |

    - この規模では、推論より Cognito の MAU の料金のほうが大きい。推論は質問の数と会話の長さに比例して増える
    - 無料利用枠：価格表には Cognito の MAU 1 万までの無料枠がある。Lambda・CloudFront・CloudWatch Logs にも毎月の無料枠があり、この規模なら超えない見込み。API Gateway の無料枠は作成後 12 か月の期間限定。講座のアカウントにどの枠が適用されるかは確かめていない
- AI ツールを使った箇所と、自分で確かめた範囲：
  - AI コーディングエージェントに、コマンドの実行（state 用バケットの作成・plan・apply・ログの取得・実装の変更と戻し）、plan とログから必要な行を取り出すこと、価格表からの単価の取得と月額の計算、この記録の下書きを任せた
  - 自分では、AWS へのログイン、画面へのログイン（仮パスワードの変更）と質問・回答の確認を行い、plan の件数と変更の種類・権限・実行先、ログの行、月額試算の前提と計算をこの記録で確かめた
- 気づき・疑問：
  - 画面の URL は誰でも開けるが、ログインできる人を `allowed_emails` で決め、API の手前で Cognito が止めるので、URL が知られても Bedrock の料金が勝手に増えることはない。一方で、ログインできる人が大量に質問すれば料金は増える。1 回の文字数と履歴の数の上限（`MAX_MESSAGE_CHARS`・`MAX_HISTORY_MESSAGES`）は Lambda にあるが、回数の上限はないので、使う人を増やすなら API Gateway の使用量プランや予算アラートも要ると思う
  - 月額試算は、トークンの単価よりも「1 回に何トークン使うか」の仮定で大きく変わった（実測の 1 問 1 答と会話の想定で約 6 倍）。会話が続くと履歴の分だけ入力が増えるので、実際の利用で 1 回あたりの入力トークン数をログで見ておくのがよいと思う

### 実装 の記録

<!-- 実装まで進んだら書きます。 -->

- 変更したところと理由：`terraform.tfvars` の `model_id` を `"us.amazon.nova-lite-v1:0"` から `"us.amazon.nova-micro-v1:0"` に変えた。Nova Micro の単価は入力 $0.035・出力 $0.14（100 万トークンあたり。価格表の `USE1-NovaMicro-input-tokens`・`USE1-NovaMicro-output-tokens`）で Lite の約 6 割なので、短い質問なら Micro で足りるかを、費用・速さ・回答の中身で確かめるため。同じ Nova なので、`index.py` のリクエストの形（`messages`・`inferenceConfig`）はそのまま使え、Lambda の権限（`Resource = "*"`）も変えずに済む
- plan の差分（最後の行と、変わるリソース）：`Plan: 0 to add, 1 to change, 0 to destroy.`。`aws_lambda_function.chat` の update in-place だけで、変わるのは環境変数 `"MODEL_ID" = "us.amazon.nova-lite-v1:0" -> "us.amazon.nova-micro-v1:0"` の 1 か所（`source_code_hash` など他の属性は変わらない）。出力の `model_id` も同じように変わる。apply の結果は `Apply complete! Resources: 0 added, 1 changed, 0 destroyed.`
- 変更の前後の結果（同じ質問での違い）：質問「サーバーレスとは何ですか？3行で教えてください。」を `aws lambda invoke` で 3 回ずつ送った

  | | 変更前（nova-lite） | 変更後（nova-micro） |
  |---|---|---|
  | ログの `Using model:` | `us.amazon.nova-lite-v1:0` | `us.amazon.nova-micro-v1:0` |
  | 入力 / 出力 tokens | 14 / 80・71・96 | 14 / 80・73・76 |
  | `Duration` | 741.90・704.69・859.82 ms | 2,620.68 ms（設定の更新直後の 1 回目。`Init Duration` 330.11 ms）・611.03・578.79 ms |
  | 1 回あたりの推論費用（平均） | 約 $0.0000206 | 約 $0.0000112（約 54%） |
  | 回答の中身 | 3 回とも 3 文前後で、「インフラの管理を事業者に任せる・自動でスケール・使った分だけ課金」を説明。3 回目は AWS Lambda などの具体例も挙げた | 3 回とも 3 文前後で、要点は同じ（「サーバーレスアーキテクチャ」「関数として提供」に触れた回もある）。2 回目に「インフラストラク」と語の途中で切れた誤り（「インフラストラクチャ」のはず）が 1 か所あった |

  - 設定（環境変数）を変えると実行環境が作り直されるので、変更直後の 1 回目はコールドスタートになった。2 回目以降は Micro のほうが少し速かった
  - この短い質問では、Micro でも回答の中身はほぼ同じで、推論費用は約半分になった。ただし語の誤りが出たので、品質は 3 回では判断しきれない。切り替えるなら、評価セットで正確さを比べてからにしたい
- 戻し方と、戻した結果：`terraform.tfvars` は Git に入っていないので、`model_id` を手で `"us.amazon.nova-lite-v1:0"` に書き直した（Git で管理するファイルは変えていないので `git restore` は不要で、`git status` にも変更は出ない）。`terraform plan -out=day7.tfplan` は `Plan: 0 to add, 1 to change, 0 to destroy.`（`"MODEL_ID" = "us.amazon.nova-micro-v1:0" -> "us.amazon.nova-lite-v1:0"` だけ）で、apply は `Apply complete! Resources: 0 added, 1 changed, 0 destroyed.`。同じ質問を送ると、ログが `Using model: us.amazon.nova-lite-v1:0`（19:13:54 JST）になり、続けて実行した `terraform plan` は `No changes.` だった

### 発展1 の記録

<!-- 発展1 まで進んだら書きます。API キーは書きません。 -->

- 接続先と、使ったモデル：
- API の仕様（認証・リクエストとレスポンスの形）：
- API キーの渡し方：
- 観測した失敗と、その原因・修正の根拠：
- 動作の結果（Lambda のログなど）：
- 元に戻した結果（発展2 に進む場合。plan の最後の行と、ログの `Using model:`）：

### 発展2 の記録

<!-- 発展2 まで進んだら書きます。plan やログは、必要な部分を貼り付けてかまいません（アカウント ID・メールアドレスは伏せます。plan は STEP 3 の手順 5 のコマンドの結果から貼ります）。 -->

- 2-1 判断の基準（Green を出す前に決めたもの）：
- 2-1 Green の変更：
- 2-1 各段階の plan の最後の行（エイリアス化・カナリア・切り替え・切り戻し）：
- 2-1 カナリアの結果（バージョンごとの回数、ログで見た違い）：
- 2-1 切り替えたか、切り戻したか、その理由：
- 2-1 切り戻しにかかった時間：
- 2-1 Terraform を通さずに切り戻したときの plan と、どちらにそろえたか：
- 2-2 使った AI と、指示（貼り付け）：
- 2-2 ① デプロイの報告と、自分の判断：
- 2-2 ② カナリアの状況の報告と、自分の判断：
- 2-2 ③ 切り替えの報告と、自分の判断：
- 2-2 AI の誤り・ルールに反した動き、自分で行った 2-1 との違い：

## 片付け

<!-- 宿題まで書き終え、もう AWS を使わないと決めたときに片付けて、この欄を書いて push します。
     期限を過ぎても発展を続ける場合は「後で行う」を選んで予定の時期を書き、片付けたらこの欄を書き直して push します。 -->

- 片付けの状況：済（2026-12-05。削除の前に、Lambda のログ全件と plan・apply の出力を手元に保存した）
- `terraform destroy` の最後の行：`Destroy complete! Resources: 36 destroyed.`（`terraform plan -destroy` で `Plan: 0 to add, 0 to change, 36 to destroy.` を確かめてから実行。約 4 分で、ほとんどは CloudFront の削除の待ち時間）
- state 用のバケットの削除（`delete-state-bucket.sh` の最後の行。バケット名に含まれるアカウント ID は伏せます）：`バケット simplechat-tfstate-<ACCOUNT_ID>-us-east-1 を削除しました。`（Versions 16 件・DeleteMarkers 9 件を削除）
  - 1 回目は、演習で使った `MSYS_NO_PATHCONV=1` を付けたまま実行したため、スクリプトの中の `terraform -chdir=/c/...` を Windows の terraform が解決できず、「terraform state list を実行できませんでした。」で止まった（何も削除されていない）。この設定を外して実行し直すと通った
