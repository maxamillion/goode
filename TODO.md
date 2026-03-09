# Goode TODO & Roadmap

This document tracks planned features, improvements, and known issues.

## Immediate Priorities (v0.1.0)

### Critical - Must Do Before Release

- [ ] **Manual Testing**
  - [ ] Full workflow test (create → start → use → stop → delete)
  - [ ] Test with Anthropic provider
  - [ ] Test with OpenAI provider
  - [ ] Test network filtering (verify blocks work)
  - [ ] Test session persistence
  - [ ] Test multiple concurrent sessions
  - [ ] Test volume cleanup

- [ ] **Bug Fixes**
  - [ ] Fix any issues found during manual testing
  - [ ] Verify goose downloads correctly in container
  - [ ] Verify secrets are properly mounted
  - [ ] Verify proxy configuration works

- [ ] **Documentation**
  - [ ] Add troubleshooting section to README
  - [ ] Document common error messages
  - [ ] Add more examples

## Short Term (v0.2.0)

### Testing

- [ ] **Unit Tests**
  - [ ] `test_volume.py` with podman mocking
  - [ ] `test_container.py` with podman mocking
  - [ ] `test_network.py` with podman mocking
  - [ ] `test_secrets.py` for secret management
  - [ ] `test_cli.py` for CLI commands
  - [ ] Achieve 80%+ code coverage

- [ ] **Integration Tests**
  - [ ] End-to-end workflow test
  - [ ] Multi-session test
  - [ ] Network filtering verification
  - [ ] Persistence verification

### Improvements

- [ ] **Error Handling**
  - [ ] Better error messages for common failures
  - [ ] Validation of workspace paths
  - [ ] Check for required tools before operations
  - [ ] Graceful handling of missing secrets

- [ ] **User Experience**
  - [ ] Add progress indicators for slow operations
  - [ ] Improve status output formatting
  - [ ] Add `goode logs <name>` command
  - [ ] Add `goode shell <name>` for direct shell access
  - [ ] Add `goode update <name>` to update goose version

- [ ] **Performance**
  - [ ] Cache goose binary downloads
  - [ ] Optimize container startup time
  - [ ] Lazy-load dependencies where possible

## Medium Term (v0.3.0)

### Git Synchronization

- [ ] Implement `git_sync.py` module
- [ ] Git ext:: protocol support
- [ ] Automatic push/pull on attach/detach
- [ ] Conflict detection and resolution
- [ ] Configuration for sync behavior

### Advanced Features

- [ ] **Per-Session Proxy**
  - [ ] Individual proxy containers per session
  - [ ] Session-specific domain filtering
  - [ ] Better isolation between sessions

- [ ] **Configuration Management**
  - [ ] `goode config edit <name>` command
  - [ ] `goode config show <name>` command
  - [ ] Configuration templates
  - [ ] Global defaults in ~/.config/goode/config.yaml

- [ ] **Volume Management**
  - [ ] `goode backup <name>` command
  - [ ] `goode restore <name>` command
  - [ ] `goode export <name>` to tar
  - [ ] `goode import <name>` from tar

- [ ] **Session Templates**
  - [ ] `goode template create <name>` command
  - [ ] `goode create --template <name>` option
  - [ ] Built-in templates for common providers

## Long Term (v1.0.0)

### Advanced Networking

- [ ] **Custom Network Policies**
  - [ ] Time-based filtering
  - [ ] Bandwidth limiting
  - [ ] Request logging and monitoring

- [ ] **VPN Integration**
  - [ ] Support for VPN connections in container
  - [ ] Custom DNS configuration

### Multi-Container Support

- [ ] **Service Containers**
  - [ ] Add database containers to sessions
  - [ ] Add Redis/cache containers
  - [ ] Docker Compose-like configuration

### Monitoring & Observability

- [ ] **Resource Monitoring**
  - [ ] CPU/memory usage tracking
  - [ ] API call counting
  - [ ] Cost estimation

- [ ] **Logging**
  - [ ] Session activity logs
  - [ ] API request logs
  - [ ] Audit trail

### Cloud Integration

- [ ] **Remote Sessions**
  - [ ] Run sessions on remote Podman hosts
  - [ ] SSH-based remote management
  - [ ] Cloud provider integration

## Quality of Life Improvements

### Shell Completion

- [ ] Bash completion script
- [ ] Zsh completion script
- [ ] Fish completion script

### IDE Integration

- [ ] VS Code extension
- [ ] IntelliJ plugin
- [ ] Emacs mode

### Configuration

- [ ] YAML configuration support (in addition to JSON)
- [ ] TOML configuration support
- [ ] Configuration validation with detailed errors
- [ ] Configuration migration tool

### Security

- [ ] Secret rotation support
- [ ] Encrypted secrets at rest
- [ ] Integration with system keyrings
- [ ] Audit logging

## Known Issues

### High Priority

- [ ] Goose binary download requires internet on first start
- [ ] No validation of provider/model combinations
- [ ] Proxy container is shared across all sessions
- [ ] No way to update goose without recreating session

### Medium Priority

- [ ] No way to resize volumes
- [ ] Configuration changes require session recreation
- [ ] No session migration between hosts
- [ ] Limited error context in some cases

### Low Priority

- [ ] ASCII art in entrypoint may not display correctly on all terminals
- [ ] No shell history persistence between sessions
- [ ] Tmux configuration is basic

## Feature Requests

_(Add user-requested features here)_

## Documentation Improvements

- [ ] Add architecture diagrams
- [ ] Add sequence diagrams for key operations
- [ ] Video tutorials
- [ ] Blog posts for common use cases
- [ ] FAQ section
- [ ] Provider-specific guides
- [ ] Migration guide from Docker-based setups

## Performance Benchmarks

- [ ] Measure container startup time
- [ ] Measure goose download time
- [ ] Measure proxy overhead
- [ ] Compare with native goose installation

## Compatibility

- [ ] Test on macOS with Podman Desktop
- [ ] Test on Windows with WSL2
- [ ] Test on different Linux distributions
- [ ] Test with different Podman versions
- [ ] Test with different Python versions

## Build & Release

- [ ] Automated testing in CI/CD
- [ ] Automated releases
- [ ] Publish to PyPI
- [ ] Create binary distributions
- [ ] Container registry for goode image
- [ ] Version compatibility matrix

## Community

- [ ] Contributing guidelines
- [ ] Code of conduct
- [ ] Issue templates
- [ ] Pull request templates
- [ ] Changelog automation

## Ideas for Future Exploration

- [ ] Support for other AI agents (not just goose)
- [ ] Plugin system for extensibility
- [ ] Web UI for session management
- [ ] Mobile app for monitoring
- [ ] Kubernetes operator for multi-user deployments
- [ ] Collaboration features (shared sessions)
- [ ] Session recording and playback
- [ ] Cost optimization recommendations
- [ ] Automatic provider fallback
- [ ] Multi-model conversations

---

## How to Use This Document

1. **Check off items** as they are completed
2. **Add new items** as they are identified
3. **Prioritize** by moving items between sections
4. **Link issues** by adding GitHub issue numbers
5. **Update regularly** during development

## Contributing

If you'd like to work on any of these items:

1. Check if there's already an issue
2. Create an issue if needed
3. Comment on the issue to claim it
4. Submit a pull request when ready

---

**Last Updated**: 2026-03-08
**Next Review**: When v0.1.0 is released
