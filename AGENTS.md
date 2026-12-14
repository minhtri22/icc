# ICC — Canonical Research Operating Rules

**Owner-approved · 2026-12-09 · V1.0 · CANONICAL**

Phạm vi: toàn bộ nghiên cứu ICC, mọi agent và reviewer. Bổ sung về phương pháp thực thi cho Charter v0.2; không sửa byte của Charter, không thay đổi tri thức khoa học hoặc lộ trình F0–F7.

## Quyết định Owner

> Đồng ý! Treo vào repo cái này thành canonical của ICC và tiếp tục quay lại với thực nghiệm nhanh chứng minh khoa học, cho phép bỏ qua toàn bộ những vấn đề liên quan tới hạ tầng. Hạ tầng chỉ cần khi đã xác định được kiến trúc nền tảng, model chứng minh được năng lực và tới phase scale mới quan tâm tới hạ tầng

## Nguyên tắc bắt buộc

1. **Scientific Knowledge First.** Mỗi công việc phải trực tiếp phân xử câu hỏi khoa học. Câu hỏi → dự đoán có thể bác bỏ → phép thử nhỏ nhất đủ phân xử → kết quả → tri thức.
2. **Minimum Sufficient Assurance.** Chỉ giữ các điều kiện bảo đảm có quan hệ trực tiếp với tính hợp lệ của claim đang kiểm chứng. Dùng môi trường khoa học tin cậy do Owner kiểm soát, mã nguồn được kiểm tra, phân tách dữ liệu theo hợp đồng, release đúng trình tự, bằng chứng có thể kiểm tra và verifier độc lập. Không tuyên bố OS/adversarial isolation nếu chưa chứng minh.
3. **Infrastructure Is Not Science.** Lỗi hạ tầng không phải FAIL của giả thuyết. Ghi nhận như technical blocker, không đưa vào scientific lineage. Không biến remediation, runtime engineering hoặc platform qualification thành nhánh nghiên cứu ICC.
4. **No Recursive Gates.** Không thêm gate vì muốn tăng mức bảo đảm chung. Mỗi yêu cầu phải nêu được nguy cơ cụ thể đối với claim và tại sao biện pháp tối thiểu hiện hữu không đủ. Không lặp lại qualification đã PASS khi thành phần liên quan không đổi.
5. **Time to Evidence.** Ưu tiên phép thử CPU nhỏ, implementation tối thiểu, đối chứng phù hợp và kết quả phân xử sớm. Exploration có thể nhỏ hơn confirmation nếu được phân loại trước; không dùng exploration để tuyên bố PASS confirmatory hay tuning theo TEST. Không tự thêm arm, seed, run, ngân sách hoặc thay đổi threshold.
6. **Production/Scale Later.** Hoãn engineering hạ tầng chuyên sâu (sandbox chống đối kháng, runtime image, hard OS thread enforcement, orchestration phân tán, scalability, production reliability) tới khi kiến trúc nền tảng được xác lập, model đã chứng minh năng lực và bước Scaling (F6 hoặc phase scale được Owner mở) thực sự yêu cầu. Chỉ giữ vận hành thiết yếu đủ chạy phép thử an toàn, hợp lệ trong ngân sách.

## Ba cấp độ

- Exploration: phép thử nhanh, nhỏ, kiểm tra được; ghi rõ phạm vi và không gọi là confirmatory.
- Scientific confirmation: giả thuyết/đối chứng, input hợp lệ, split độc lập, config/seed/metric/budget khóa trước kết quả, chứng cứ, verifier độc lập theo claim, PASS/FAIL/UNRESOLVED đúng phạm vi.
- Scale/production: chỉ đầu tư hệ thống, bảo mật chống đối kháng, distributed execution và tối ưu hạ tầng khi đã có căn cứ khoa học và nhu cầu scale.

Các quy tắc trên không bỏ nguyên tắc nhân quả, chống leakage, ngân sách, tính tái lập, provenance, quyền thực thi, hoặc an toàn thực tế. Không được vô hiệu hóa kiểm soát của nền tảng, bypass lease, chuyển một thao tác bị từ chối sang đường khác, cấp quyền vượt scope, hoặc coi một policy trong repo là runtime grant. Nếu công cụ không cho phép một thao tác, dừng thao tác đó; không đổi nhãn để vượt giới hạn. Phân biệt sự thiếu khả năng bảo đảm với lỗi khoa học.

## Áp dụng ngay cho ICC F2 / LC01

- Bảo toàn thiết kế V01 tại 616ec82068d8da7df17d623ba34875ee0a1f9946, chỉnh lý Reviewer B tại 9c30c0f8ff240e93138b1423d0f37e971ab3c647, kết quả F0/F1 và technical qualification 7/7.
- Hoãn restricted runtime, OS role isolation, runtime image engineering và supervisor nâng cao; các RB02–RB06 chưa chạy không trở thành PASS. Không xem đó là prerequisite mặc định của trusted scientific assay mới, không lặp lại kiểm định hạ tầng.
- Trusted Scientific Execution: model/learner chỉ nhận TRAIN X/y hợp lệ, commitment table/split và roster được khóa trước training; kiểm tra độc lập encoding/split; seal đủ 12 snapshots trước TEST release; evaluator không cập nhật, verifier độc lập, không feedback/tuning. Báo rõ đây là procedural assurance, không phải sandbox chống đối kháng. Nếu leakage hoặc dữ liệu/giới hạn sai, INVALID theo hợp đồng.
- Giữ nguyên A/B, 3 paired seeds 113/227/349, 6 runs x 1000 updates, 512 TRAIN / 256 TEST, 12 panels, 6000 updates, 3,081,216 native logical forwards, 13,824 contrast joins; CPU FP64, 4 OS worker threads (sampled theo Owner approval), BLAS 1, RSS 2 GiB, 1800 s gồm 60 s terminal reserve, artifacts 64 MiB, 0 retry. Giữ tiêu chí khoa học và quyết định Reviewer B. Không ngầm đổi giới hạn.
- Ưu tiên một trình tự nhỏ, trực tiếp dùng các module model/custodian/learner/evaluator/verifier đã có và evidence tối thiểu theo prereg; không framework mới. Các thao tác thực thi phải được phép và đúng hợp đồng.
- Quyết định Owner ngày 2026-12-09 thay đổi phương pháp bảo đảm, không sửa kết quả lịch sử. Quyền roster/TRAIN/TEST trước đó bị khóa rõ ràng trong receipt V01; policy chung này không tự mở chúng. Owner chỉ cần quyết định trực tiếp về custody/TRAIN và sau acquisition closure về TEST theo thiết kế; không thêm vòng infrastructure review.
- Không ghi governance hoặc infrastructure vào lineage.md. Không merge mã nghiên cứu chưa nghiệm thu vào main. Không mở F3 tự động.

**Scientific Knowledge First.**

## Bổ sung Owner — 2026-12-14: Author tự QA (CANONICAL)

Owner quyết định: “không mở nhiều nghiệm thu độc lập nữa, phải tự QA vì đây là nghiên cứu cá nhân”. Áp dụng ngay cho ICC. Điều khoản mới ưu tiên hơn mọi yêu cầu mở phiên Reviewer B / distinct acceptance mặc định trong quy trình cũ; bảo toàn nguyên trạng các nghiệm thu lịch sử và thiết kế khoa học đã khóa.

- Author chịu trách nhiệm trọn vòng câu hỏi → thiết kế → triển khai → thực thi được cấp quyền → tự QA → phân xử → ghi tri thức. Không tạo phiên reviewer tách biệt hoặc gate nghiệm thu độc lập mặc định. Chỉ thực hiện review bên ngoài khi Owner yêu cầu cụ thể.
- Tự QA dựa vào raw evidence, kiểm tra mã/nguồn, tính lại kết quả bằng verifier hoặc phương pháp kiểm tra riêng, đối soát negative controls, leakage, split, budget, provenance và terminal theo claim. Phân biệt verifier độc lập về logic/data flow với một phiên reviewer độc lập về tổ chức. Không gọi tự QA là distinct independent acceptance.
- Dùng lại bằng chứng đã đủ, không chạy lại hoặc tạo checkpoint/gate chỉ vì cần đổi nhãn nghiệm thu. Báo đúng giới hạn, sai lệch và uncertainty. Giữ tiêu chí PASS/FAIL/UNRESOLVED/INVALID theo prereg; không tự tăng budget, sửa threshold, bỏ đối chứng hoặc thay scientific admission bằng policy.
- Quyền thực thi, custody, lease và các khóa roster/TRAIN/TEST hiện hành vẫn có hiệu lực đến khi được cấp quyền đúng hợp đồng. Không bypass. Không thêm lỗi hạ tầng hoặc governance vào lineage.md.
