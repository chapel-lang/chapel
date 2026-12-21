/*
 * Copyright 2020-2026 Hewlett Packard Enterprise Development LP
 * Copyright 2004-2019 Cray Inc.
 * Other additional copyright holders may be indicated within.
 *
 * The entirety of this work is licensed under the Apache License,
 * Version 2.0 (the "License"); you may not use this file except
 * in compliance with the License.
 *
 * You may obtain a copy of the License at
 *
 *     http://www.apache.org/licenses/LICENSE-2.0
 *
 * Unless required by applicable law or agreed to in writing, software
 * distributed under the License is distributed on an "AS IS" BASIS,
 * WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
 * See the License for the specific language governing permissions and
 * limitations under the License.
 */

/**/
module TomlHelpers {
import List.list;
import MasonUtils.MasonError;
import TOML.Toml;

proc readStringsFromTable(toml: borrowed Toml, in fields: _tuple,
                          extraFieldsError=true,
                          missingFieldsError=true): fields.type throws {
  assert(toml.tomlType == "toml", "Expected a TOML table");
  proc _tuple.find(key: string) {
    for i in 0..<this.size do if this(i) == key then return i;
    return -1;
  }

  var res: fields.type;
  for k in toml.keys() {
    var idx = fields.find(k);
    if idx != -1 {
      if toml[k]!.tomlType != "string" then
        throw new MasonError("Expected '%s' to be a string".format(k));
      res[idx] = toml[k]!.s;
      fields[idx] = ""; // mark as found
    } else if extraFieldsError {
      throw new MasonError("Unexpected field '%s'".format(k));
    }
  }
  if missingFieldsError {
    for i in 0..<fields.size do if fields[i] != "" then
      throw new MasonError("Missing required field '%s'".format(fields(i)));
  }
  return res;
}

proc iterableToTomlArray(iterable, transform:?=none): [] shared Toml? {
  record myTransform {}
  proc myTransform.this(x) {
    const tempRes = if transform.type != nothing then transform(x) else x;
    if tempRes.type == shared Toml? then
      return tempRes;
    else
      return new shared Toml?(tempRes);
  }
  const myTransformInstance = new myTransform();
  const res = [i in iterable] myTransformInstance(i);
  return res;
}

}
