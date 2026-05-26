$chars = @(
    @{id="lin_kai"; prompt="Anime portrait, Chinese mobile game style. Handsome young male warrior, red tassel helmet, passionate expression, holding Yangzhou battle flag, warrior robes, confident naive smile. White background, full body, card game style, vibrant colors, cute anime art."},
    @{id="hong_gong"; prompt="Anime portrait, Chinese mobile game style. Cool mature woman with glasses, holding account book, stern oppressive gaze, office attire, girlfriend authority aura. White background, full body, card game style, vibrant colors, anime art."},
    @{id="lin_lord"; prompt="Anime portrait, Chinese mobile game style. Dignified middle-aged alliance leader, commander uniform, waving battle flag, majestic authoritative pose. White background, full body, card game style, vibrant colors, anime art."},
    @{id="cao_prime"; prompt="Anime portrait, Chinese mobile game style. Elderly strategist, ancient military advisor robes, ornamental feather fan, abacus, cunning fox smile, wise old man. White background, full body, card game style, vibrant colors, anime art."},
    @{id="qing_jun"; prompt="Anime portrait, Chinese mobile game style. Cold masked assassin, black clothing, night raid outfit, ruthless expression, assassination stance. White background, full body, card game style, vibrant colors, anime art."},
    @{id="hua_luo"; prompt="Anime portrait, Chinese mobile game style. Gentle healing support character, flower wreath, healing aura, warm smile, pink and white robes. White background, full body, card game style, vibrant colors, anime art."},
    @{id="shen_ji"; prompt="Anime portrait, Chinese mobile game style. Angry暴走chicken character, explosion hair, furious expression, chaotic energy, comedic rage. White background, full body, card game style, vibrant colors, funny anime art."},
    @{id="feng_zi"; prompt="Anime portrait, Chinese mobile game style. Berserker warrior, battle scars on face, glowing when low HP, crazy laugh, bloodthirsty expression. White background, full body, card game style, vibrant colors, anime art."},
    @{id="b_lin"; prompt="Anime portrait, Chinese mobile game style. Two-faced character, standing between two factions, confused expression, grass is greener on the other side, opportunist. White background, full body, card game style, vibrant colors, anime art."},
    @{id="xiao_luo_ke"; prompt="Anime portrait, Chinese mobile game style. Confused little kid character, pointing wrong direction, lost expression, child prodigy chaos. White background, full body, card game style, vibrant colors, funny anime art."},
    @{id="zhan_fengyun"; prompt="Anime portrait, Chinese mobile game style. Food蹭达person, holding chopsticks, eating with hands, fishing around attitude, satisfied smirk. White background, full body, card game style, vibrant colors, anime art."},
    @{id="zhan_feifei"; prompt="Anime portrait, Chinese mobile game style. Betrayer character, holding phone to send location, mysterious smile, two-faced, spy outfit. White background, full body, card game style, vibrant colors, anime art."},
    @{id="fanzhuo_hufa"; prompt="Anime portrait, Chinese mobile game style. Big bodyguard, defending food table, protective stance,霸占expression, burly muscular build. White background, full body, card game style, vibrant colors, anime art."},
    @{id="zhan_accountant"; prompt="Anime portrait, Chinese mobile game style. Accountant with glasses, holding abacus, account books, pretending to be busy, confused look. White background, full body, card game style, vibrant colors, anime art."},
    @{id="tianji_hanjiangxue"; prompt="Anime portrait, Chinese mobile game style. BBQ stall owner, smiling warmly while collecting money, holding BBQ skewers, mischievous glint in eyes. White background, full body, card game style, vibrant colors, anime art."},
    @{id="tianji_qing"; prompt="Anime portrait, Chinese mobile game style. Power-hungry ruler, wearing crown, integration aura, ambitious smile, commanding presence. White background, full body, card game style, vibrant colors, anime art."},
    @{id="tianji_huoren"; prompt="Anime portrait, Chinese mobile game style. Troublemaker holding fan to fan flames, exaggerated expression, watching chaos unfold, eating watermelon. White background, full body, card game style, vibrant colors, anime art."},
    @{id="beifa"; prompt="Anime portrait, Chinese mobile game style. Enemy general with imposing aura, heroic stance, frontal attack posture, acknowledges worthy opponent. White background, full body, card game style, vibrant colors, anime art."},
    @{id="captain"; prompt="Anime portrait, Chinese mobile game style. Ship captain, holding helm, charging forward pose, straightforward heroic spirit. White background, full body, card game style, vibrant colors, anime art."},
    @{id="nan_guimi"; prompt="Anime portrait, Chinese mobile game style. Commander with microphone, vocal tactics, confident pose, verbal sparring stance. White background, full body, card game style, vibrant colors, anime art."},
    @{id="beifa_advisor"; prompt="Anime portrait, Chinese mobile game style. Military strategist with map, tactical deployment posture,沙盘analysis, confident early game advantage. White background, full body, card game style, vibrant colors, anime art."},
    @{id="jiuge_pishen"; prompt="Anime portrait, Chinese mobile style. Scheming politician, holding official documents, integration glow, cunning political smile. White background, full body, card game style, vibrant colors, anime art."},
    @{id="jiuge_xiaoshuai"; prompt="Anime portrait, Chinese mobile game style. Innocent-faced character shrugging, palms up, not my fault expression, just arrived here. White background, full body, card game style, vibrant colors, anime art."},
    @{id="jiuge_feng_lixi"; prompt="Anime portrait, Chinese mobile game style. Alliance leader with token, summoning stance, commanding army, born to lead. White background, full body, card game style, vibrant colors, anime art."},
    @{id="jiuge_ziyuan"; prompt="Anime portrait, Chinese mobile game style. Warehouse keeper with gold coins, resource management, logistics support,后勤保障. White background, full body, card game style, vibrant colors, anime art."},
    @{id="jiuge_wenshu"; prompt="Anime portrait, Chinese mobile game style. Secretary with official documents, posting notices, morale debuff aura, process compliance. White background, full body, card game style, vibrant colors, anime art."}
)

$outputDir = "C:\Users\Administrator\hushao-conquer\frontend\public\chars"
$workspaceDir = "C:\Users\Administrator\.mavis\sessions\mvs_e112337b6b7443d3bccea37f600d4244\workspace"
$argsFile = "C:\Users\Administrator\hushao-conquer\img_args.json"

$count = 0
foreach ($char in $chars) {
    $count++
    Write-Host "[$count/26] Generating $($char.id)..."
    
    $json = @{"prompt" = $char.prompt} | ConvertTo-Json
    [System.IO.File]::WriteAllText($argsFile, $json)
    
    $result = mavis mcp call matrix matrix_generate_image --file $argsFile 2>&1
    $output = $result -join ""
    
    # Get local path from output_url (not cdn url)
    if ($output -match '"output_url"\s*:\s*"([^"]*(?:workspace|matrix-media)[^"]*)"') {
        $localPath = $Matches[1]
        $localPath = $localPath -replace '\\', '/'
        $destPath = Join-Path $outputDir "$($char.id).png"
        
        if (Test-Path $localPath) {
            Copy-Item $localPath $destPath -Force
            Write-Host "  -> Saved: $destPath"
        } else {
            Write-Host "  -> File not found: $localPath"
        }
    } else {
        Write-Host "  -> Failed: $output"
    }
    
    Start-Sleep -Seconds 3
}

Write-Host ""
Write-Host "=== Done! All 26 characters generated. ==="
Get-ChildItem $outputDir | Select-Object Name, Length