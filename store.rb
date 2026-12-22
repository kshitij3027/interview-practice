require 'json'
require 'thread'

class Store
  def initialize(path = File.join(__dir__, 'fixtures/labs.json'))
    @labs = JSON.parse(File.read(path)).to_h { |lab| [lab.fetch('id'), lab] }
    @lock = Mutex.new
  end

  def read(&block)
    @lock.synchronize { Marshal.load(Marshal.dump(block.call(@labs))) }
  end

  def change(&block)
    @lock.synchronize { Marshal.load(Marshal.dump(block.call(@labs))) }
  end
end
