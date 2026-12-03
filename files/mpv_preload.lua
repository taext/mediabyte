-- Resolve the next YouTube stream while the current entry plays.
local mp = require "mp"
local utils = require "mp.utils"
local pending
local using_resolved_url = false

local function discard()
    if pending and pending.request then
        mp.abort_async_command(pending.request)
    end
    pending = nil
end

mp.register_event("file-loaded", function()
    discard()
    local position = mp.get_property_number("playlist-playing-pos", -1)
    local next_url = mp.get_property("playlist/" .. (position + 1) .. "/filename", "")
    if not next_url:match("^https://www%.youtube%.com/watch%?v=[%w_%-]+$") then
        return
    end

    local entry = {url = next_url}
    pending = entry
    local args = {
        "yt-dlp", "--ignore-config", "--no-playlist", "--skip-download",
        "--dump-single-json", "--socket-timeout", "8", "--retries", "0",
    }
    local format = mp.get_property("options/ytdl-format", "")
    if format ~= "" then
        args[#args + 1] = "-f"
        args[#args + 1] = format
    end
    args[#args + 1] = "--"
    args[#args + 1] = next_url
    entry.request = mp.command_native_async({
        name = "subprocess",
        playback_only = false,
        capture_stdout = true,
        capture_stderr = true,
        args = args,
    }, function(success, result)
        entry.request = nil
        if pending ~= entry or not success or not result or result.status ~= 0 then
            return
        end
        local stream = utils.parse_json(result.stdout or "")
        if stream and type(stream.url) == "string"
            and stream.url:match("^https://[%w%-]+%.googlevideo%.com/")
            and not stream.requested_formats and not stream.fragments
            and not stream.cookies and not stream.is_live then
            entry.stream = stream
        end
    end)
end)

mp.add_hook("on_load", 5, function()
    using_resolved_url = false
    local entry = pending
    discard()
    local stream = entry and entry.stream
    if not stream or entry.url ~= mp.get_property("stream-open-filename") then
        return
    end
    if (tonumber(stream.available_at) or 0) > os.time() then
        return
    end

    local headers = stream.http_headers or {}
    if headers["User-Agent"] and not mp.get_property_bool("option-info/user-agent/set-from-commandline") then
        mp.set_property("file-local-options/user-agent", headers["User-Agent"])
    end
    if headers.Referer and not mp.get_property_bool("option-info/referrer/set-from-commandline") then
        mp.set_property("file-local-options/referrer", headers.Referer)
    end
    mp.set_property("stream-open-filename", stream.url)
    using_resolved_url = true
end)

mp.add_hook("on_load_fail", 5, function()
    if using_resolved_url then
        -- The cached URL is already consumed, so retry through MPV's normal hook.
        mp.commandv("playlist-play-index", "current")
    end
end)

mp.register_event("shutdown", discard)
