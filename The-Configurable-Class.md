The `Configurable` class provides the basic framework for managing the configuration of objects.  The `Configurable` class provides a standard interface for:
* Configuring an object from a string (`ConfigureFromMap`, `ConfigureFromString`, `ConfigureOption`);
* Saving an object’s configuration to a string (`GetOptionString`, `GetOption`, `ToString`);
* Comparing to configured objects for equivalence (`AreEquivalent`);
* Listing the configuration options for an object (`GetOptionsNames`);
* Get the underlying options struct(s) for an object (`GetOptions`)
* Initializing the object (`PrepareOptions`)
* Validating the configured objects (`ValidateOptions`)

These operations are typically provided by the `Configurable` class by inheriting from the class and registering the associated options with the infrastructure.  To register an object with the `Configurable` infrastructure, an `OptionTypeInfo` map and associated options object must be registered.  This registration is almost always done in the constructor:
<pre>
`static std::unordered_map<std::string, OptionTypeInfo>`
    `block_based_table_type_info = { /* Register all the Options */};`
`BlockBasedTableFactory::BlockBasedTableFactory(`
    `const BlockBasedTableOptions& _table_options)`
    `: table_options_(_table_options) {`
  `InitializeOptions();`
  `RegisterOptions(&table_options_, &block_based_table_type_info);`
`}`
</pre>

Most `Configurable` classes use a struct (e.g, `PlainTableOptions`, `BlockBasedTableOptions`) to store their configuration data.  An instance of this struct is a member of the `Configurable` class and contains the configuration data for that instance.  These structs should typically define a "static const char *kName()" method that defines their name/class with this configurable object (e.g. `BlockBasedTableOptions`)

Some objects may have multiple configuration objects, which can all be registered via calling `RegisterOptions` with the different option sets.

In order to be retrieved via the `GetOptions` method, the InstanceOptions must define a method `static const char *kName()`.  This method should return the name of this struct (e.g, `BlockBasedTableOptions`).
`struct BlockBasedTableOptions {
  static const char* kName() { return "BlockTableOptions"; };
  // The Table Properties
};
const auto new_bbto = options.table_factory->GetOptions<BlockBasedTableOptions>();`

Using the kName methodology, the `BlockBasedTableOptions` was registered with the factory in the constructor and can be returned -- with type-checking -- via the `GetOptions` method.


## OptionTypeInfo and OptionTypeMap
The `OptionTypeInfo` class associates a field in the InstanceOptions struct (via its offset), with how to configure that field.  The `OptionTypeInfo` contains the offset of the field within the struct, as well as its type (e.g, `kInt`, `kString`, etc).  The `OptionTypeFlags` provide additional information about how the infrastructure should treat this field.  For discussion on advanced `OptionTypes` (such as Structs, Pointers, Vectors, Enums), refer to the Advanced OptionTypes section below.

A static map of names to `OptionTypeInfo` is used to associate an option name with the field (`OptionTypeInfo`) object.  The name will be how that option is referred to for configuration and option settings.  Within an object, names must be unique.


## Advanced Configurable Methods

The `Configurable` class also provides methods to initialize (`PrepareOptions`) and validate (`ValidateOptions`).  Classes should override these methods if they have any custom initialization or validation logic.  By default, these methods will initialize and validate, respectively any options that are themselves `Configurable` or `Customizable`.

`PrepareOptions` is used to complete any initialization of an object.  For example, the `PrepareOptions` for `Cache` may set up the shards.  Once an object has successfully been prepared, it is considered immutable and only options that are marked as `kMutable` can be changed via the configuration methods.

The `ValidateOptions` method is used to check that the settings for the current object are valid for this configuration.  Classes should override this method to apply any custom logic they may have.  

## Advanced Option Types
### Enumerated Types
The `OptionTypeInfo` supports generic enumerated types via the `OptionTypeInfo::Enum` constructor.  Option enums take an argument that is the mapping between the string and enum values.  This mapping controls how enums are represented as strings.

### Option Structures
Some options have embedded structures within them.  The `OptionTypeInfo::Struct` constructor handles them.  This constructor takes an additional `OptionTypeInfo` mapping that is used to process the fields in the structure.

### Vectors
A vector of options can be created using the `OptionTypeInfo::Vector` API.  This constructor takes an additional argument denoting the type of the vector elements.  This additional argument is used for determining how to parse and serialize individual elements in the vector.

### Pointers
Some members of the InstanceOption struct may be pointers.  To properly dereference pointers, they should use the proper `OptionTypeFlag` to indicate if it the member variable is a raw `(Pointer* p)`, shared `(std::shared<Pointer> p)`, or unique `(std::unique<Pointer> p)` pointer reference. Pointers are most typically used for `Configurable` and `Customizable` objects.

### Customizable Objects
An InstanceOption may contain other `Customizable` objects (for example, an `Env` inside of a `DBOptions`).  This type of `OptionTypeInfo` is typically created via the `OptionTypeInfo::AsCustom` methods.  The `AsCustom` methods will use the `Customizable` infrastructure to create and manage embedded customizable options.

### Lambda Function Pointers
An `OptionTypeInfo` can also be created specifying custom parse, serialize, and equality functions.  When specified, these functions replace the default behavior for the given `OptionType`.  These functions could be used, for example, to guarantee that an option is within a given range of values.

