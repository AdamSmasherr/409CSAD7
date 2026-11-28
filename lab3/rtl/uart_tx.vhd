library ieee;
use ieee.std_logic_1164.all;

-- UART 8N1 transmitter. All logic uses clk; no generated clock is used.
entity uart_tx is
  generic (CLKS_PER_BIT : positive := 104);
  port (
    clk, reset : in std_logic; -- Synchronous active-high reset.
    start : in std_logic;     -- One-cycle request, accepted only when idle.
    data_in : in std_logic_vector(7 downto 0);
    txd : out std_logic;      -- Idle high, LSB first.
    busy, done : out std_logic
  );
end entity;

architecture rtl of uart_tx is
  type state_t is (IDLE, START_BIT, DATA_BITS, STOP_BIT);
  signal state : state_t := IDLE;
  signal count : natural range 0 to CLKS_PER_BIT-1 := 0;
  signal bit_index : natural range 0 to 7 := 0;
  signal payload : std_logic_vector(7 downto 0) := (others => '0');
begin
  assert CLKS_PER_BIT >= 4 report "CLKS_PER_BIT must be >= 4" severity failure;
  busy <= '0' when state = IDLE else '1';
  txd <= '0' when state = START_BIT else
         payload(bit_index) when state = DATA_BITS else '1';

  process(clk)
  begin
    if rising_edge(clk) then
      done <= '0';
      if reset = '1' then
        state <= IDLE;
        count <= 0;
        bit_index <= 0;
        payload <= (others => '0');
      else
        case state is
          when IDLE =>
            count <= 0;
            if start = '1' then
              payload <= data_in; -- Further input changes cannot alter frame.
              bit_index <= 0;
              state <= START_BIT;
            end if;
          when START_BIT | DATA_BITS | STOP_BIT =>
            if count = CLKS_PER_BIT-1 then
              count <= 0;
              case state is
                when START_BIT => state <= DATA_BITS;
                when DATA_BITS =>
                  if bit_index = 7 then
                    state <= STOP_BIT;
                  else
                    bit_index <= bit_index + 1;
                  end if;
                when STOP_BIT =>
                  state <= IDLE;
                  done <= '1';
                when others => null;
              end case;
            else
              count <= count + 1;
            end if;
        end case;
      end if;
    end if;
  end process;
end architecture;
