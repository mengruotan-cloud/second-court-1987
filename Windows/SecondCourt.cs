// SPDX-License-Identifier: MIT
using System;
using System.Diagnostics;
using System.IO;
using System.IO.Compression;
using System.Reflection;
using System.Security.Cryptography;
using System.Text;
using System.Windows.Forms;

[assembly: AssemblyTitle("对门也在听")]
[assembly: AssemblyProduct("Second Court 1987")]
[assembly: AssemblyCompany("mengruotan-cloud")]
[assembly: AssemblyDescription("北岭量具厂家属二舍 · 离线游戏")]
[assembly: AssemblyCopyright("mengruotan-cloud · MIT (code) / CC BY 4.0 (art, story and audio)")]
[assembly: AssemblyVersion("1.0.0.0")]
[assembly: AssemblyFileVersion("1.0.0.0")]

static class SecondCourt {
    static readonly string Home = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "SecondCourt", "1987");
    static readonly string Pointer = Path.Combine(Home, "player.location");
    static readonly string Original = "7d28be5f8256feec792ac63c8e6c6fab03fdc001971dc0da2a43f06f01b9e2ca";

    static string Hash(Stream stream) {
        using (SHA256 sha = SHA256.Create())
            return BitConverter.ToString(sha.ComputeHash(stream)).Replace("-", "").ToLowerInvariant();
    }
    static bool Matches(string path, bool allowOriginal) {
        try {
            if (String.IsNullOrWhiteSpace(path) || !Path.IsPathRooted(path) ||
                !path.EndsWith(".html", StringComparison.OrdinalIgnoreCase) || path.StartsWith(@"\\") ||
                !File.Exists(path) || new Uri(path).IsUnc) return false;
            using (var file = File.OpenRead(path)) {
                if (file.Length != Payload.Length && !(allowOriginal && file.Length == 113637670L)) return false;
                string digest = Hash(file);
                return digest == Payload.Digest || (allowOriginal && digest == Original);
            }
        } catch (IOException) {return false;}
          catch (UnauthorizedAccessException) {return false;}
          catch (ArgumentException) {return false;}
          catch (UriFormatException) {return false;}
    }
    static Stream Inflate() {
        var source = Assembly.GetExecutingAssembly().GetManifestResourceStream("SecondCourt.Offline");
        if (source == null) throw new InvalidDataException("找不到内置的游戏数据。");
        return new GZipStream(source, CompressionMode.Decompress);
    }
    static string Restore(string folder) {
        Directory.CreateDirectory(folder);
        var dest = Path.Combine(folder, "对门也在听.html");
        if (Matches(dest, false)) return dest;
        if (File.Exists(dest)) {
            // Never overwrite a modified page or an earlier release.
            dest = Path.Combine(folder, "SecondCourt-" + Payload.Digest.Substring(0,16) + ".html");
            if (Matches(dest, false)) return dest;
        }
        if (File.Exists(dest)) dest = Path.Combine(folder, "SecondCourt-" + Guid.NewGuid().ToString("N") + ".html");
        string stage = Path.Combine(folder, Guid.NewGuid().ToString("N") + ".partial");
        try {
            using (var input = Inflate())
            using (var sink = new FileStream(stage, FileMode.CreateNew, FileAccess.ReadWrite, FileShare.None)) {
                input.CopyTo(sink, 131072);
                sink.Position = 0;
                if (sink.Length != Payload.Length || Hash(sink) != Payload.Digest)
                    throw new InvalidDataException("游戏数据校验失败。请重新下载完整的 EXE。");
            }
            try { File.Move(stage, dest); }
            catch (IOException) { if (!Matches(dest, false)) throw; }
        } finally { if (File.Exists(stage)) File.Delete(stage); }
        return dest;
    }
    static string Resolve() {
        try {
            if (File.Exists(Pointer)) {
                var path = File.ReadAllText(Pointer, Encoding.UTF8).Trim();
                if (Matches(path, true)) return path;
            }
        } catch (IOException) {} catch (UnauthorizedAccessException) {}
        return Restore(Home);
    }
    static string Browser() {
        // Only fixed, standard installation paths. No shell interpolation or PATH search.
        string[] folders = {
            Environment.GetFolderPath(Environment.SpecialFolder.ProgramFiles),
            Environment.GetFolderPath(Environment.SpecialFolder.ProgramFilesX86),
            Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData)
        };
        foreach (var name in new []{@"Google\Chrome\Application\chrome.exe", @"Microsoft\Edge\Application\msedge.exe"}) {
            foreach (var folder in folders) {
                if (String.IsNullOrEmpty(folder)) continue;
                string path = Path.Combine(folder, name);
                if (File.Exists(path)) return path;
            }
        }
        return null;
    }
    static ProcessStartInfo LaunchInfo(string path) {
        string browser = Browser();
        if (browser == null) return new ProcessStartInfo(path) {UseShellExecute = true};
        return new ProcessStartInfo(browser, "--app=\"" + new Uri(path).AbsoluteUri + "\" --start-maximized") {
            WorkingDirectory = Path.GetDirectoryName(path), UseShellExecute = false
        };
    }
    [STAThread]
    public static int Main(string[] args) {
        try {
            if (args.Length == 1 && args[0] == "--check") {
                using (var input = Inflate()) return Hash(input) == Payload.Digest ? 0 : 3;
            }
            if (args.Length == 2 && args[0] == "--extract") {
                Restore(Path.GetFullPath(args[1]));
                return 0;
            }
            if (args.Length == 2 && args[0] == "--use-existing") {
                string value = Path.GetFullPath(args[1]);
                if (!Matches(value, true)) return 4;
                Directory.CreateDirectory(Home);
                File.WriteAllText(Pointer, value, new UTF8Encoding(false));
                return 0;
            }
            if (args.Length == 1 && args[0] == "--check-launch") {
                string target = Resolve();
                var info = LaunchInfo(target);
                return Matches(target, true) && File.Exists(info.FileName) ? 0 : 5;
            }
            if (args.Length != 0) return 2;
            Process.Start(LaunchInfo(Resolve()));
            return 0;
        } catch (Exception ex) {
            if (args.Length == 0)
                MessageBox.Show("没能打开《对门也在听》。请确认磁盘留有 150 MB 空间，且已安装 Chrome 或 Edge。\r\n\r\n" +
                    ex.Message, "对门也在听", MessageBoxButtons.OK, MessageBoxIcon.Error);
            return 1;
        }
    }
}
