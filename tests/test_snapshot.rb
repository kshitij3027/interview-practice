require 'minitest/autorun'
require 'open3'
require 'rbconfig'
require_relative '../snapshot'

class SnapshotTest < Minitest::Test
  ROOT = File.expand_path('..', __dir__)
  def fixture
    JSON.parse(File.read(File.join(ROOT, 'fixtures/snapshot.json')))
  end

  def test_retry_and_input_immutability
    raw = fixture
    before = Marshal.dump(raw)
    result = Snapshot.load(raw)
    assert_equal [7, 7, 10], %w[folders blobs files].map { |k| result[k].size }
    assert_equal before, Marshal.dump(raw)
  end

  def test_conflicting_duplicate
    raw = fixture
    raw['blobs'] << raw['blobs'][0].merge('bytes' => 1)
    assert_raises(InvalidSnapshot) { Snapshot.load(raw) }
  end

  def test_cycle
    raw = fixture
    raw['folders'].find { |r| r['id'] == 'archive' }['parent'] = 'photos'
    assert_raises(InvalidSnapshot) { Snapshot.load(raw) }
  end

  def test_missing_reference
    raw = fixture
    raw['files'][0]['blob'] = 'missing'
    assert_raises(InvalidSnapshot) { Snapshot.load(raw) }
  end

  def test_empty
    assert_equal({ 'folders' => [], 'blobs' => [], 'files' => [] }, Snapshot.load({ 'folders' => [], 'blobs' => [], 'files' => [] }))
  end

  def test_cli_validation
    out, err, status = Open3.capture3(RbConfig.ruby, File.join(ROOT, 'cli.rb'), '--validate', File.join(ROOT, 'fixtures/snapshot.json'))
    assert status.success?, err
    assert_equal({ 'folders' => 7, 'blobs' => 7, 'files' => 10 }, JSON.parse(out))
  end
end
