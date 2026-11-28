library ieee;
use ieee.std_logic_1164.all;

-- Full-duplex UART. Parallel data is consumed when rx_valid is asserted.
-- There is no receive FIFO: the consumer must sample each valid pulse.
entity uart_top is
  generic (CLKS_PER_BIT : positive := 104);
  port (
    clk, reset, tx_start : in std_logic;
    tx_data : in std_logic_vector(7 downto 0);
    txd, tx_busy, tx_done : out std_logic;
    rxd : in std_logic;
    rx_data : out std_logic_vector(7 downto 0);
    rx_valid, rx_error, rx_busy : out std_logic
  );
end entity;

architecture rtl of uart_top is
begin
  tx : entity work.uart_tx
    generic map (CLKS_PER_BIT => CLKS_PER_BIT)
    port map (clk => clk, reset => reset, start => tx_start,
      data_in => tx_data, txd => txd, busy => tx_busy, done => tx_done);
  rx : entity work.uart_rx
    generic map (CLKS_PER_BIT => CLKS_PER_BIT)
    port map (clk => clk, reset => reset, rxd => rxd,
      data_out => rx_data, valid => rx_valid,
      frame_error => rx_error, busy => rx_busy);
end architecture;
