'use strict';
// Planning-only: project the LLM recall result using the installed canonical serializer.
const { projectProhibitions, dispositionForProhibition } = require('/home/Yuki/workspace/argonauts-uat-v111-20261122/home/.hermes/profiles/argonauts-uat-builder/gsd-core/bin/lib/probe-core.cjs');
const items = [
  { requirement_id: 'REQ-06', category: 'transparency', status: 'unresolved', verification: null, resolution: null, reason: 'PRD A1とD-01の未確認来歴を保持し採用判断へ引き継ぐ', statement: '任意選択と未指定互換について、PRD A1の再確認を追加承認済みと表示してはならない。' },
  { requirement_id: 'REQ-07', category: 'transparency', status: 'unresolved', verification: null, resolution: null, reason: 'D-09と親AD-4の動作・受容・保証の区別を保持する', statement: '数字算入の試験や文書検査の成功を、Phase04/05の人間受容完了や未承認のOS・Python対応保証に読み替えてはならない。' },
];
console.log(JSON.stringify({ projected: projectProhibitions(items), dispositions: items.map(item => dispositionForProhibition(item)) }, null, 2));
