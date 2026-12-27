-- The probe of play.scn: plays a command list in our program. Each time the
-- program waits for a command, it writes the state to UU_LOG, as original.lua.
local pinesy = ...
local out = assert(io.open(os.getenv("UU_LOG"), "w"))
local cmds = {}
for l in io.lines(os.getenv("UU_CMDS")) do cmds[#cmds + 1] = l end
local m = manager.machine
local mem = m.devices[":maincpu"].spaces["program"]
local STAGE_TITLE, STAGE_INPUT, STAGE_AGAIN = 4, 5, 6
local POS, INPUTS, SEED, FLAGS, ROOM = 11, 13, 14, 16, 69   -- uu_state_t in src/uu.h

local uu
local function stage() return mem:read_u8(uu + 8) end
local function hex(a, n)
    local t = {}
    for i = 0, n - 1 do t[#t + 1] = string.format("%02x", mem:read_u8(a + i)) end
    return table.concat(t)
end
local function wait(n) for _ = 1, n do coroutine.yield() end end
-- Each scroll clears row 23 last. By then the new line is in row 20.
local lines = {}
local function cell(row, col) return 0x6000 + ((row + 4) * 40 + col + 4) * 2 end
line_tap = mem:install_write_tap(cell(23, 0), cell(23, 0), "lines", function()
    local t = {}
    for col = 0, 31 do
        local c = mem:read_u8(cell(20, col))
        local attr = mem:read_u8(cell(20, col) + 1)
        if c < 32 or (attr ~= 2 and attr ~= 4) then return end  -- a picture is mapped here
        t[#t + 1] = string.format("%02x", c)
    end
    lines[#lines + 1] = table.concat(t)
end)
local function dump(tag)
    local t = {}
    for row = 10, 21 do
        for col = 0, 31 do
            t[#t + 1] = string.format("%02x", mem:read_u8(cell(row, col)))
        end
    end
    out:write("CMD ", tag, "\nSEED ", mem:read_u16(uu + SEED), "\nVARS ", hex(uu + FLAGS, 53),
        "\nROOM ", hex(uu + ROOM, 13), "\nTEXT ", table.concat(t), "\nLINES ", table.concat(lines, " "), "\n")
    lines = {}
    out:flush()
end
-- With UU_PICTURES set, saves Layer 2 at each command, and at "%graph" in a
-- list, which presses GRAPH twice. pictures.py reads the dumps.
local shots = 0
local function shot(what)
    if not os.getenv("UU_PICTURES") then return end
    shots = shots + 1
    pinesy.layer2(string.format("%03d", shots))
    out:write("SHOT ", shots, " ", what, " ", mem:read_u8(uu + POS), "\n")
    out:flush()
end
local function typed(text)
    pinesy.type(text)
    repeat wait(1) until not pinesy.typing()
end
local co = coroutine.create(function()
    repeat
        wait(10)
        for a = 0x8000, 0xbf00 do
            if mem:read_u32(a) == 0x54535555 and mem:read_u32(a + 4) == 0x00455441 then uu = a end
        end
    until uu
    print(string.format("uu: state at %04x", uu))
    local screens = { "loading", "title" }
    while stage() ~= STAGE_INPUT do
        if stage() == STAGE_TITLE then
            wait(10)
            shot(table.remove(screens, 1))
            typed("{SPACE}")
        end
        wait(5)
    end
    dump("(start)")
    shot("enhanced")
    for _, c in ipairs(cmds) do
        -- "=n v" gives flag n the value v
        local n, v = c:match("^=(%d+) (%d+)")
        if n then
            n, v = tonumber(n), tonumber(v)
            mem:write_u8(uu + FLAGS + n - 60, v)
            goto continue
        end
        if c == "%graph" then
            for _, mode in ipairs { "original", "enhanced" } do
                typed("{GRAPH}")
                wait(300)
                shot(mode)
            end
            goto continue
        end
        do
        local at, rest = c:match("^@(%d+) (.*)")
        if at then
            mem:write_u8(uu + POS, tonumber(at))
            mem:write_u8(uu + FLAGS + 28, 105)
            mem:write_u8(uu + FLAGS + 23, 0)
            mem:write_u8(uu + FLAGS + 24, 0)
            for i = 1, 9 do mem:write_u8(uu + FLAGS + i, 20) end
            c = rest
        end
        local inputs = mem:read_u8(uu + INPUTS)
        typed(c .. "{ENTER}")
        while stage() ~= STAGE_INPUT or mem:read_u8(uu + INPUTS) == inputs do
            if stage() == STAGE_AGAIN then
                wait(2)
                dump(c .. " (end)")
                c = "Y"
                typed("y")
            end
            wait(1)
        end
        wait(1)
        dump(c)
        shot("enhanced")
        end
        ::continue::
    end
    out:write("DONE\n")
    out:close()
    m:exit()
end)
uu_play = emu.add_machine_frame_notifier(function()
    if m.time:as_double() < 7 or coroutine.status(co) == "dead" then return end
    local ok, e = coroutine.resume(co)
    if not ok then out:write("ERR ", tostring(e), "\n"); out:close(); m:exit() end
end)
