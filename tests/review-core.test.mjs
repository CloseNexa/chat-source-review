import assert from 'node:assert/strict';
import {test} from 'node:test';
import {readFileSync} from 'node:fs';
import {spawnSync} from 'node:child_process';
import {review} from '../web/review-core.js';

const fixture = name => JSON.parse(readFileSync(new URL(`../examples/${name}.json`, import.meta.url), 'utf8'));

test('matching and deliberate failure fixtures agree with Python CLI', () => {
  for (const name of ['pass', 'fail']) {
    const result = spawnSync('python3', ['review_log.py', `examples/${name}.json`], {encoding: 'utf8'});
    assert.equal(result.status, name === 'pass' ? 0 : 1);
    assert.deepEqual(review(fixture(name)), JSON.parse(result.stdout));
  }
});

test('same source name in another workspace is an independent mismatch', () => {
  const data = fixture('pass');
  data.cases[0].observed_workspace = 'demo-store-b';
  assert.deepEqual(review(data).mismatches.map(x => x.field), ['workspace']);
});

test('unknown, empty and surrounding-whitespace evidence is rejected', () => {
  for (const value of [null, '', ' ', 23, ' v2']) {
    const data = fixture('pass');
    data.cases[0].observed_version = value;
    assert.throws(() => review(data), /observed_version/);
  }
  const data = fixture('pass');
  data.cases[0].observed_outcome = 'uncertain';
  assert.throws(() => review(data), /Unknown outcome/);
});

test('duplicate IDs and malformed cases cannot yield a passing report', () => {
  for (const data of [null, [], {}, {cases: []}, {cases: [null]}, {cases: [[]]}]) {
    assert.throws(() => review(data));
  }
  const data = fixture('pass');
  data.cases.push({...data.cases[0]});
  assert.throws(() => review(data), /Duplicate/);
});

test('all four recorded mismatches are retained, including markup as plain data', () => {
  const data = fixture('pass');
  data.cases[0].case_id = '<img src=x onerror=alert(1)>';
  for (const field of ['workspace', 'source', 'version']) data.cases[0][`observed_${field}`] = '<script>example</script>';
  data.cases[0].observed_outcome = 'human_review';
  const result = review(data);
  assert.equal(result.mismatches.length, 4);
  assert.equal(result.mismatches[0].case_id, data.cases[0].case_id);
});

