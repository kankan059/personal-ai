param([switch]$Test)
[Console]::InputEncoding=[Text.Encoding]::UTF8
$s=New-Object -ComObject SAPI.SpVoice
$t=New-Object -ComObject SAPI.SpObjectToken
try {
$t.SetId('HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Speech_OneCore\Voices\Tokens\MSTTS_V110_enIN_HeeraM')
$s.Voice=$t
} catch {$s.Voice=$s.GetVoices('Gender=Female').Item(0)}
if($Test){
$s.Voice.GetDescription()
$f=New-Object -ComObject SAPI.SpFileStream
$f.Format.Type=18
$f.Open((Join-Path $PWD 'sample.wav'),3,$false)
$s.AudioOutputStream=$f
[void]$s.Speak('Please open the calculator.')
$f.Close()
}else{[void]$s.Speak([Console]::In.ReadToEnd(),16)}
