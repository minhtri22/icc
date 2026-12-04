# Danh mục bản địa hóa tài liệu ICC

**Operation** `ICC_VIETNAMESE_DOCUMENTATION_LOCALIZATION_V01`  
**Nguồn chung của mọi bản đối chiếu và diễn giải** [`94a99a6c7289756e5bffca49c4819da9fe10bbea`](https://github.com/minhtri22/icc/commit/94a99a6c7289756e5bffca49c4819da9fe10bbea)  
**Nhánh** `docs/icc-vietnamese-localization-v01`

Các bản song hành chỉ phục vụ đọc và đối chiếu (translation-only / non-authoritative). Bản nguồn tại commit đã chốt có thẩm quyền đối với trạng thái, điều kiện nghiệm thu và nội dung khoa học hoặc kỹ thuật. Các bản song hành phản ánh thời điểm được mô tả trong nguồn. SHA-256 được tính trên toàn bộ byte của mỗi tệp. Những bảng dưới đây là hồ sơ bản địa hóa tài liệu.

## Ánh xạ và mã băm

| Đường dẫn gốc | Git blob gốc | SHA-256 gốc | Bản song hành | SHA-256 bản song hành |
|---|---|---|---|---|
| [README.md](https://github.com/minhtri22/icc/blob/94a99a6c7289756e5bffca49c4819da9fe10bbea/README.md) | `288870fcc899bbcaf62d17687439ba0d596944c8` | `a047e984373132beaf1795385547fe554b4632ebc02f62953945c9873f5f83b8` | [README_VI.md](../README_VI.md) | `8ccc98b636ae793f7b384e2d2b6783f2cb94d4f310755b097479db6edea1f78a` |
| [docs/F0.4.md](https://github.com/minhtri22/icc/blob/94a99a6c7289756e5bffca49c4819da9fe10bbea/docs/F0.4.md) | `9ad652c4004bd0d84ec89bb804469367b077077c` | `dedb9539c5dccaca6a0d39e5358082051ce8f1e25bd7bcc326347dff35216270` | [docs/F0.4_VI.md](./F0.4_VI.md) | `6178f1776826cbbc9464b4a6117ce22188fb90de84d1681eb9257fb332524c8c` |
| [docs/ICC_F1_PR03_CC03_TECHNICAL_BINDING_V01.md](https://github.com/minhtri22/icc/blob/94a99a6c7289756e5bffca49c4819da9fe10bbea/docs/ICC_F1_PR03_CC03_TECHNICAL_BINDING_V01.md) | `615dc2b07e925efd46493d8f2355b257367875cd` | `d1e34ec8d3c65f4579c89f3e03e65d00788ba65a75f95f16fbbe258e526faa5b` | [docs/ICC_F1_PR03_CC03_TECHNICAL_BINDING_V01_VI.md](./ICC_F1_PR03_CC03_TECHNICAL_BINDING_V01_VI.md) | `47409475255e1333b2cb708dfbd01c66b0e05189f37daf22a96a87b9d0dc5702` |
| [docs/ICC_F1_PR03_CC03_NON_ROSTER_FIXTURE_MANIFEST_V01.json](https://github.com/minhtri22/icc/blob/94a99a6c7289756e5bffca49c4819da9fe10bbea/docs/ICC_F1_PR03_CC03_NON_ROSTER_FIXTURE_MANIFEST_V01.json) | `813f15d52c27df792294fc689e3692861f987d3f` | `35d5d63f3b8ae0f2c88593256548f5a8a26793d46548111eb7f715a885e62b07` | [docs/ICC_F1_PR03_CC03_NON_ROSTER_FIXTURE_MANIFEST_V01_VI.md](./ICC_F1_PR03_CC03_NON_ROSTER_FIXTURE_MANIFEST_V01_VI.md) | `c1133e152cc799cece4c6cdd0f47aa4aec1d581271582a85f2a4b7d4bc43e13a` |

Có hai bản dịch toàn văn mới, một bản F0.4 song hành dịch các mục tiếng Anh và một bản diễn giải manifest. JSON nguồn vẫn là đơn vị máy đọc có thẩm quyền. Danh mục này không tự ghi SHA-256 của chính nó.

## Kiểm kê tại mốc nguồn

Cây Git có 59 tệp, gồm 38 Markdown, 8 JSON, 1 bảng SHA-256, 2 diff, 8 tệp Python và 2 tệp cấu hình Git. Đã kiểm tra phần mở đầu của mọi Markdown để phân loại ngôn ngữ và vai trò, đọc sâu các ứng viên dịch, và kiểm tra manifest di chuyển để nhận diện hồ sơ lưu giữ. Nội dung kỹ thuật bằng tiếng Anh trong tài liệu đã viết bằng tiếng Việt được giữ theo cách dùng của nguồn. Các tệp JSON, cấu hình, diff, mã nguồn và bảng mã băm được kiểm kê theo loại. PR03 có một manifest JSON được diễn giải trong bảng ánh xạ.

| Đường dẫn Markdown | Git blob tại mốc nguồn | Kết quả rà soát |
|---|---|---|
| `README.md` | `288870fcc899bbcaf62d17687439ba0d596944c8` | Bản dịch song hành. |
| `archive/charter/ICC_AR01_AR11_ORIGINAL_SCOPE_AND_REGRESSION.md` | `ac579221133ec6f11519918add3321d26efeb400` | Tiếng Anh hoặc hỗn hợp, hồ sơ bằng chứng Charter lưu trữ ngoài phạm vi dịch. |
| `archive/charter/ICC_AUTHOR_ADJUDICATION_AND_REVIEW_HANDOFF_20261202.md` | `e09eba3d09e492a0ddb19d994941768cabd54924` | Đã có nội dung tiếng Việt, giữ nguyên. |
| `archive/charter/ICC_CHARTER_V02_R01_AUTHOR_REMEDIATION_AND_AR_REGRESSION.md` | `36a209eca45e17766f30b857a7504f1db46bb929` | Tiếng Anh hoặc hỗn hợp, hồ sơ bằng chứng Charter lưu trữ ngoài phạm vi dịch. |
| `archive/charter/ICC_HISTORICAL_AR_SCOPE_SOURCE_COMPARISON_20261202.md` | `e47f705ffdfbf0ac8976862899a4d020921873fd` | Tiếng Anh hoặc hỗn hợp, hồ sơ bằng chứng Charter lưu trữ ngoài phạm vi dịch. |
| `archive/charter/NEURAL_FOUNDATIONS_CHARTER_V01_VI.md` | `2dfc20efe74ca38a021e49e596f1e10c047019b3` | Đã có nội dung tiếng Việt, giữ nguyên. |
| `archive/charter/NEURAL_FOUNDATIONS_CHARTER_V02_REVIEW_CANDIDATE_R01_VI.md` | `63928892bc4dd57bac2730d0e726ec8218972b95` | Đã có nội dung tiếng Việt, giữ nguyên. |
| `archive/charter/NEURAL_FOUNDATIONS_CHARTER_V02_REVIEW_CANDIDATE_VI.md` | `9d97d9b6c61c0625f7ffd8c2f0c85d95ad241260` | Đã có nội dung tiếng Việt, giữ nguyên. |
| `archive/f0.2/F0.2_v0.2.md` | `84d86438c226882e113b3f831f674247af631515` | Nội dung chính đã có tiếng Việt. |
| `docs/F0.1.md` | `9abdb0873f41ef19d9f02e1c37925a1e163ee307` | Nội dung chính đã có tiếng Việt. |
| `docs/F0.2.md` | `bece94c4f49d00d34e4fcbd47485ba9cddd9f647` | Nội dung chính đã có tiếng Việt. |
| `docs/F0.3.md` | `99e12c65b5ea4958d4b30c21a63b375cd6ab2388` | Nội dung chính đã có tiếng Việt. |
| `docs/F0.4.md` | `9ad652c4004bd0d84ec89bb804469367b077077c` | Dịch các mục tiếng Anh, giữ nội dung Việt từ §4. |
| `docs/F0.5.md` | `841e2c5dd85aef3d68c830c7b036b6aa25348fc6` | Nội dung chính đã có tiếng Việt. |
| `docs/ICC_CGFA_F1_CAPABILITY_INTAKE_V01_VI.md` | `aaabc9843315dcf2a422ada84d823b88901162f0` | Đã có nội dung tiếng Việt, giữ nguyên. |
| `docs/ICC_CGFA_F1_KNOWLEDGE_INTAKE_V01_VI.md` | `78ab552c1f6687b2d2b8b5fb6582e32af82364d3` | Đã có nội dung tiếng Việt, giữ nguyên. |
| `docs/ICC_CH_EM_V031_AEB_RECIPIENT_INTAKE_RECEIPT_V01_VI.md` | `ddbfa80d3c3fd195e9c30e6627081b370f26a930` | Đã có nội dung tiếng Việt, giữ nguyên. |
| `docs/ICC_C_KTR_SCIENTIFIC_SYNTHESIS_AND_KNOWLEDGE_REGISTER_V01_VI.md` | `ca9dde4c210b69ef750b39354a35cf803458d8f5` | Đã có nội dung tiếng Việt, giữ nguyên. |
| `docs/ICC_F0_6_CC03_PRECODE_FORMAL_ACCEPTANCE_AND_CLOSEOUT_RECEIPT_V01_VI.md` | `24b8f120eb1b5e96aa383d660ec8829fa987875e` | Đã có nội dung tiếng Việt, giữ nguyên. |
| `docs/ICC_F0_6_CC03_SCIENTIFIC_PRECODE_V01_VI.md` | `0cfbadd5851d2af2b4d0ff91941c51e0b2a2b040` | Đã có nội dung tiếng Việt, giữ nguyên. |
| `docs/ICC_F0_6_CC03_SCIENTIFIC_PRECODE_V02_VI.md` | `c345767d25ce943f8f7f739e601aa6d400f1be9a` | Đã có nội dung tiếng Việt, giữ nguyên. |
| `docs/ICC_F0_6_OPENING_AND_PRECODE_CONTRACT_V01_VI.md` | `bf89464c7ad555a355265b7cca1023366ade836a` | Đã có nội dung tiếng Việt, giữ nguyên. |
| `docs/ICC_F0_7_OPENING_CONTRACT_V01_VI.md` | `781aff015f7aef5adf033093ed6de9edf6f6a63b` | Đã có nội dung tiếng Việt, giữ nguyên. |
| `docs/ICC_F0_FINAL_CLOSEOUT_DOSSIER_V01_VI.md` | `f49cfa65a5ae63e8507d6ddf7eec94ad6ae84043` | Đã có nội dung tiếng Việt, giữ nguyên. |
| `docs/ICC_F0_FINAL_DISTINCT_ACCEPTANCE_AND_CLOSEOUT_RECEIPT_V01_VI.md` | `0d9d2d4db3c130bb3accf90e189a764f96dd55ca` | Đã có nội dung tiếng Việt, giữ nguyên. |
| `docs/ICC_F0_R_FORMAL_CLOSEOUT_RECEIPT_V01_VI.md` | `8555c5496f11cac35b3e5ef876acb85d1d864a2d` | Đã có nội dung tiếng Việt, giữ nguyên. |
| `docs/ICC_F0_R_OPENING_CONTRACT_V01_VI.md` | `37e70ccf2d3db6c38d83ee39802fad6945a352cc` | Đã có nội dung tiếng Việt, giữ nguyên. |
| `docs/ICC_F0_R_RESEARCH_CAPABILITY_AND_DEPENDENCY_REASSESSMENT_V01_VI.md` | `e98274074bc198eb487036b4ce4b0e0e5c8acddd` | Đã có nội dung tiếng Việt, giữ nguyên. |
| `docs/ICC_F0_R_ROADMAP_REASSESSMENT_V01_VI.md` | `580153b4c9613376a6aeda1b2dc6b4542aac5d42` | Đã có nội dung tiếng Việt, giữ nguyên. |
| `docs/ICC_F0_R_SCIENTIFIC_FOUNDATION_REASSESSMENT_V01_VI.md` | `7df98c709e6618aeb4d3db1a5da7e42335adf340` | Đã có nội dung tiếng Việt, giữ nguyên. |
| `docs/ICC_F1_CC03_REFERENCE_IMPLEMENTATION_ADMISSION_SPECIFICATION_V01_VI.md` | `d64e478b29ffe01fd8bd3892f5d3252e79e8376d` | Đã có nội dung tiếng Việt, giữ nguyên. |
| `docs/ICC_F1_PR02_FORMAL_SPECIFICATION_ACCEPTANCE_RECEIPT_V01_VI.md` | `5480b62a3a09c5891093cf04c08ace3391149ab2` | Đã có nội dung tiếng Việt, giữ nguyên. |
| `docs/ICC_F1_PR03_CC03_TECHNICAL_BINDING_V01.md` | `615dc2b07e925efd46493d8f2355b257367875cd` | Bản dịch song hành. |
| `docs/ICC_F1_PRIMITIVE_RESEARCH_OPENING_CONTRACT_V01_VI.md` | `96d71f47a87942f9548d565a967d44f59216c1e0` | Đã có nội dung tiếng Việt, giữ nguyên. |
| `docs/ICC_MRS_INTERIM_CONSOLIDATED_KNOWLEDGE_AND_TOOL_INTAKE_V01_VI.md` | `b13beac3639922e218f1f45794c3d26760b519d0` | Đã có nội dung tiếng Việt, giữ nguyên. |
| `docs/ICC_SFALT_F0_SCIENTIFIC_KNOWLEDGE_INTAKE_V01_VI.md` | `d4c631cee90bb53c09563122bb2583210d3c86e0` | Đã có nội dung tiếng Việt, giữ nguyên. |
| `docs/ICC_THINKING_CONSOLIDATED_KNOWLEDGE_AND_TOOL_INTAKE_V01_VI.md` | `2b0e93e62cd9cd08f1982a45883f9bc6afd32677` | Đã có nội dung tiếng Việt, giữ nguyên. |
| `docs/NEURAL_FOUNDATIONS_CHARTER_V02_TARGETED_SUCCESSOR_VI.md` | `63928892bc4dd57bac2730d0e726ec8218972b95` | Đã có nội dung tiếng Việt, giữ nguyên. |

## Tài liệu ở các nhánh khác

Đã so cây của 16 nhánh tại thời điểm kiểm kê, gộp các cặp đường dẫn/blob trùng nhau. Ba Markdown sau chỉ xuất hiện ngoài mốc PR03. Các tệp riêng còn lại ở các nhánh khác thuộc gói chuyển giao, gồm bốn JSON, một bảng mã băm, một ZIP và ba tệp mã nguồn. Việc xuất bản giới hạn ở tài liệu nguồn có mặt tại mốc PR03.

| Đường dẫn | Commit nhánh lúc kiểm kê | Git blob | Phân loại |
|---|---|---|---|
| `docs/ICC_C_KTR_SCIENTIFIC_SYNTHESIS_AND_KNOWLEDGE_REGISTER_V02_VI.md` | `b02af0d68f989aa20c99aadcb9bff465c6bbd48f` | `cedae4450e78a219db704ca7a369ee5021a963b0` | Đã có nội dung tiếng Việt, chỉ có ở nhánh C-KTR V02. |
| `docs/ICC_STRATEGIC_VISION_AND_FRAMEWORK_EVOLUTION_CHARTER_V01.md` | `abfe2198e6b77fef3d171b682079dcf7b874f947` | `bb40cf671e261f6f5d5ebf0d83794daabfd9ea6f` | Nội dung chính tiếng Việt, chỉ có ở nhánh Strategic Charter. |
| `transfers/ch_em_v031/system_capability_v01/ICC_TO_CH_EM_V031_TRANSFER_REPORT_V01.md` | `073dc163c4e7c50dc7f70014b20ac3bbb5c435b9` | `76786ae74052a18e5dc73228ca2929cc304c2b2d` | Tiếng Anh, báo cáo lưu giữ thuộc gói chuyển giao ở nhánh riêng. |
