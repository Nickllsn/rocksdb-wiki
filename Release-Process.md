# Release Number
Release number consists of three part: <major_version>.<minor_version>.<patch_version>. An example would be 6.8.2.

There are not objective criteria to distinguish a major version and a minor version. All features and improvements can go to minor versions, and they are applicable to new options, option default changes or public API change if needed.

A major version is usually made when several major features or improvements become stable.

Only bug fixes go to patch releases. No option of public API change is will be made in patch releases within a minor version, unless they cannot be unavoidable to fix a critical bug.

# Compatibility Between Releases
See [[RocksDB Compatibility Between Different Releases]].

# Release Frequency
Minor release is time-based. The target is to release one minor version every month.  

# Release Branching
Minor versions have their own releases cut from master. They are named like 6.8.fb. New bug fixes are backported to the branch. Releases will be tagged at commits in the release branch.

Here is an example:
```
-----+---------------------+-----------------------------------> branch: master
     |                     |
     |                     +--------(*)---------(*)---------------> branch 3.2.fb
     |                             3.2.0        3.2.1
     |
     +-----(*)----------(*)---------(*)---> branch: 3.1.fb
          3.1.0        3.1.1       3.1.2
```
All bug fixes go to release branches need to first to go master, and back port from the newest release branch to older ones. Note that some release branches may have been cut but not yet releases, so don't forget to backport bugs to there too. For example, one a bug is found that needs to be backported to 3.1. Here is the order:
```
-----+---------------------+-----------------------------------[fix]-> branch: master
     |                     |                                     |  
     |                     |                                     V
     |                     +--------(*)---------(*)------------[fix]---(*)-> branch 3.2.fb
     |                             3.2.0        3.2.1            |    3.2.2
     |                                                           V
     +-----(*)----------(*)---------(*)------------------------[fix]---(*)-> branch: 3.1.fb
          3.1.0        3.1.1       3.1.2                              3.1.3
```

# Maven Release
(Under construction)
