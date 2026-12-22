require 'minitest/autorun'
require_relative '../store'
require_relative '../domain'

class DomainTest < Minitest::Test
  def setup
    @inventory = Inventory.new(Store.new)
  end
  def test_lab_metadata
    assert_equal %w[north south], @inventory.labs.map { |l| l['id'] }
    assert_equal %w[receiving prep instrument], @inventory.labs.first['stations']
  end
  def test_label_search_and_isolation
    assert_equal %w[S01 S02], @inventory.list('north', ' shared ').map { |s| s['id'] }
    assert_equal ['S01'], @inventory.list('south', 'shared').map { |s| s['id'] }
  end
  def test_note_change_and_noop
    assert_equal 4, @inventory.note('north', 'S01', 3, 'Updated')['revision']
    assert_equal 4, @inventory.note('north', 'S01', 4, 'Updated')['revision']
    assert_equal 'South only', @inventory.list('south').first['note']
  end
  def test_stale_and_invalid_notes
    assert_equal 409, assert_raises(DomainError) { @inventory.note('north', 'S01', 2, 'x') }.status
    assert_equal 400, assert_raises(DomainError) { @inventory.note('north', 'S01', true, 'x') }.status
    assert_equal 'Seal intact', @inventory.list('north').first['note']
  end
  def test_unknown_specimen
    assert_equal 404, assert_raises(DomainError) { @inventory.note('north', 'S06', 1, 'x') }.status
  end
  def test_returned_data_is_detached
    @inventory.list('north').first['note'] = 'local mutation'
    assert_equal 'Seal intact', @inventory.list('north').first['note']
  end
end
