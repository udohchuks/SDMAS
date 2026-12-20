# D014 T011 W012
import unittest
import serve


class TestServe(unittest.TestCase):
    def test_pinned_version(self):
        self.assertEqual(serve.VLLM_VERSION, "0.35.0")
        self.assertEqual(serve.PYTHON, "3.12")
        self.assertNotEqual(serve.VENV, "/workspace/robotalk/.venv")

    def test_paper_settings(self):
        cmd = serve.command()
        for pair in (["--dtype", "bfloat16"], ["--max-model-len", "16384"],
                     ["--gpu-memory-utilization", "0.70"], ["--limit-mm-per-prompt", '{"image":3}'],
                     ["--mm-processor-kwargs", '{"min_pixels":262144,"max_pixels":262144}'],
                     ["--mm-processor-cache-gb", "2"]):
            i = cmd.index(pair[0])
            self.assertEqual(cmd[i + 1], pair[1])
        self.assertIn("--enable-prefix-caching", cmd)
        self.assertIn("--enable-auto-tool-choice", cmd)
        self.assertEqual(cmd[:3], [f"{serve.VENV}/bin/vllm", "serve", "Qwen/Qwen3.5-2B"])

    def test_parsers(self):
        cmd = serve.command()
        self.assertEqual(cmd[cmd.index("--tool-call-parser") + 1], "qwen3_coder")
        self.assertEqual(cmd[cmd.index("--reasoning-parser") + 1], "qwen3")

    def test_image_cap_guard(self):
        with self.assertRaises(ValueError):
            serve.command(image_cap=12)
        cmd = serve.command(image_cap=12, diagnostic=True)
        self.assertIn('{"image":12}', cmd)

    def test_install_lines(self):
        lines = serve.install_lines()
        self.assertTrue(any(f"vllm=={serve.VLLM_VERSION}" in l for l in lines))
        self.assertTrue(any("libegl1" in l and "libgl1" in l for l in lines))
        self.assertTrue(any(f"-p {serve.PYTHON}" in l for l in lines))


if __name__ == "__main__":
    unittest.main()
