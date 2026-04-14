-- Script Lua untuk membaca log game dan mengirim ke Discord
-- Untuk game yang support Lua scripting (seperti beberapa game dengan mod support)

-- Konfigurasi
local WEBHOOK_URL = "https://discordapp.com/api/webhooks/1467778589117120710/fBVFVRMKu1RuXboNazgApIuLQri3_v8YK22snDsXGfXcDWnjbBc9mNDLf97GKiUxRNsx"
local LOG_FILE = "fish_log.txt"  -- File untuk menyimpan log (opsional, untuk dibaca Python)
local COOLDOWN = 5  -- Detik cooldown antar kirim (hindari spam)

-- Variabel
local last_sent = 0
local last_log_line = ""

-- Fungsi untuk mengirim ke Discord via HTTP
function sendToDiscord(message)
    -- Catatan: Lua murni tidak punya HTTP client built-in
    -- Perlu library seperti luasocket atau gunakan curl via os.execute
    -- Atau simpan ke file dan biarkan Python yang kirim
    
    -- Opsi 1: Simpan ke file, Python yang kirim
    local file = io.open(LOG_FILE, "a")
    if file then
        file:write(os.date("[%Y-%m-%d %H:%M:%S] ") .. message .. "\n")
        file:close()
    end
    
    -- Opsi 2: Kirim langsung via curl (jika tersedia)
    -- local cmd = string.format('curl -X POST -H "Content-Type: application/json" -d \'{"content":"🐟 ada yg dapet ikann !!\\n%s"}\' %s', message, WEBHOOK_URL)
    -- os.execute(cmd)
end

-- Fungsi untuk parse log line dan ekstrak info ikan
function parseFishLog(log_line)
    -- Contoh format: "[Server]: PlayerName obtained a FishName (weight) with a 1 in 2K chance!"
    -- Atau format lain sesuai game
    
    if string.find(log_line, "obtained") and string.find(log_line, "chance") then
        -- Ekstrak informasi
        local player = string.match(log_line, "%[Server%]:%s*([%w]+)")
        local fish = string.match(log_line, "obtained a ([%w%s]+) %(")
        local weight = string.match(log_line, "%(([%d%.]+)kg%)")
        local chance = string.match(log_line, "(%d+) in (%d+[Kk]?) chance")
        
        if player and fish then
            return {
                player = player,
                fish = fish,
                weight = weight or "?",
                chance = chance or "?"
            }
        end
    end
    
    return nil
end

-- Fungsi untuk membaca log game
-- Ini perlu disesuaikan dengan cara game menyimpan log
function readGameLog()
    -- Opsi 1: Baca dari file log game (jika game menyimpan log ke file)
    -- local log_file = io.open("game_log.txt", "r")
    -- if log_file then
    --     local line = log_file:read("*line")
    --     log_file:close()
    --     return line
    -- end
    
    -- Opsi 2: Baca dari chat/log API game (jika ada)
    -- return getChatMessage()  -- Fungsi dari game API
    
    -- Opsi 3: Hook ke fungsi print/log game
    -- return hookGameLog()
    
    return nil
end

-- Hook ke fungsi log game (jika memungkinkan)
-- Ini perlu disesuaikan dengan game engine yang digunakan
function hookGameLog()
    -- Contoh untuk game yang menggunakan print() untuk log
    local original_print = print
    print = function(...)
        local args = {...}
        local message = table.concat(args, " ")
        
        -- Cek apakah ini log ikan
        if string.find(message, "obtained") and string.find(message, "chance") then
            local fish_info = parseFishLog(message)
            if fish_info then
                local current_time = os.time()
                if current_time - last_sent >= COOLDOWN then
                    local formatted = string.format("%s obtained a %s (%skg) with a %s chance!", 
                        fish_info.player, fish_info.fish, fish_info.weight, fish_info.chance)
                    sendToDiscord(formatted)
                    last_sent = current_time
                end
            end
        end
        
        -- Tetap panggil print asli
        original_print(...)
    end
end

-- Main loop (jika script berjalan terus)
function main()
    while true do
        local log_line = readGameLog()
        
        if log_line and log_line ~= last_log_line then
            local fish_info = parseFishLog(log_line)
            
            if fish_info then
                local current_time = os.time()
                if current_time - last_sent >= COOLDOWN then
                    local formatted = string.format("%s obtained a %s (%skg) with a %s chance!", 
                        fish_info.player, fish_info.fish, fish_info.weight, fish_info.chance)
                    sendToDiscord(formatted)
                    last_sent = current_time
                end
            end
            
            last_log_line = log_line
        end
        
        -- Tunggu sebelum cek lagi
        os.execute("sleep 1")  -- Linux
        -- atau
        -- os.execute("timeout /t 1 /nobreak >nul")  -- Windows
    end
end

-- Catatan penting:
-- 1. Script ini perlu disesuaikan dengan game engine yang digunakan
-- 2. Beberapa game mungkin perlu mod/plugin khusus untuk inject Lua
-- 3. Alternatif: Simpan log ke file, lalu Python yang baca dan kirim ke Discord
-- 4. Atau gunakan game API jika tersedia

print("Fish Log Reader Lua Script loaded")
print("Sesuaikan dengan game engine dan log format yang digunakan")

